"""pets_given.py: given. The solution of l04_features/petsdata.py (Lab 4), for the sessions that come after it.
Do not edit: tools/make_common.py writes this file from the lab's solution."""

# petsdata.py (Lab 4): the image pipeline of the course: how an image becomes a tensor that a network can take, in
# batches, fast enough to keep the network busy; and the training loop used by the later labs.
#
#     eval_crop(img, size)                 the centre square of an image, resized to size x size (the test policy)
#     train_crop(img, size)                a random resized crop and a random flip (the training policy)
#     throughput(loader, batches)          images per second that a DataLoader delivers
#     PetsDataset(split, size, train, ...) the pet images as a PyTorch Dataset of (normalised image, breed)
#     loader(split, size, train, ...)      a DataLoader over a PetsDataset
#     evaluate(model, loader)              the model's predictions and accuracy on a loader
#     fit(model, train, val, epochs, ...)  AdamW, one warm-up epoch then a cosine decay, optional label smoothing and
#                                          mixing of images (Lab 5); prints one line an epoch
#     species_of(breeds)                   0 cat, 1 dog, for each breed number
# Images are uint8 tensors (3, H, W) as cv.read_image gives them; the transforms return float32 in [0, 1].
import math
import os
import sys
import time

import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import cv  # noqa: E402
from geometry_given import random_crop_params  # noqa: E402


def _resize(x, size):
    return F.interpolate(x[None], size=(size, size), mode="bilinear", align_corners=False, antialias=True)[0]


def eval_crop(img, size):
    """The test-time policy: cut the largest centred square (side = the shorter side; when the difference is odd,
    the extra pixel is left at the bottom or the right), resize it to size x size (bilinear, antialias=True) and
    return float32 in [0, 1]. Every test image is seen the same way: nothing random."""
    _, H, W = img.shape
    s = min(H, W)
    top, left = (H - s) // 2, (W - s) // 2
    return _resize(img[:, top:top + s, left:left + s].float() / 255, size)


def train_crop(img, size, scale=(0.25, 1.0)):
    """The training policy: a random crop from geometry_given.random_crop_params(H, W, None, scale) (the parameters
    in the order top, left, height, width; generator None means PyTorch's global random numbers, which the
    DataLoader seeds differently in each worker), resized to size x size as in eval_crop, then flipped left to
    right if torch.rand(1) < 0.5. Return float32 in [0, 1]."""
    _, H, W = img.shape
    top, left, h, w = random_crop_params(H, W, None, scale)
    x = _resize(img[:, top:top + h, left:left + w].float() / 255, size)
    if torch.rand(1).item() < 0.5:
        x = x.flip(-1)
    return x


def throughput(loader, batches=20):
    """Images per second that loader delivers: take one batch first (it starts the worker processes, which is slow
    and happens once), then time the next `batches` batches with time.perf_counter and divide the number of images
    by the time. Do nothing with the batches: this measures the pipeline alone. Return (images per second, the
    seconds that the first batch took)."""
    it = iter(loader)
    t0 = time.perf_counter()
    next(it)
    first = time.perf_counter() - t0
    n = 0
    t0 = time.perf_counter()
    for _ in range(batches):
        x, _ = next(it)
        n += len(x)
    return n / (time.perf_counter() - t0), first


class PetsDataset(torch.utils.data.Dataset):
    """Item k of a split: (the image, normalised with the ImageNet mean and spread, float32 (3, size, size); the
    breed, 0-36). train=True uses train_crop, else eval_crop. limit keeps the first `limit` images of each breed
    (Lab 6 trains on few images per breed); names keeps only the images named."""

    def __init__(self, split, size=96, train=False, limit=None, names=None):
        df = cv.pets(split)
        if names is not None:
            df = df[df.name.isin(set(names))]
        if limit is not None:
            df = df.groupby("breed_id", group_keys=False).head(limit)
        self.df = df.reset_index(drop=True)
        self.size, self.train = size, train
        self.names = self.df.name.tolist()
        self.labels = torch.tensor(self.df.breed_id.values)

    def __len__(self):
        return len(self.df)

    def __getitem__(self, k):
        img = cv.read_image(self.names[k])
        x = train_crop(img, self.size) if self.train else eval_crop(img, self.size)
        return cv.normalise(x), self.labels[k]


def loader(split, size=96, train=False, batch_size=64, workers=0, **kw):
    """A DataLoader over PetsDataset(split, size, train, **kw): shuffled when train (dropping a last batch of one
    image, which batch norm cannot use), in order otherwise."""
    ds = PetsDataset(split, size, train, **kw)
    return torch.utils.data.DataLoader(ds, batch_size=batch_size, shuffle=train, num_workers=workers,
                                       drop_last=train and len(ds) % batch_size == 1,
                                       persistent_workers=workers > 0)


def species_of(breeds):
    """0 for a cat breed, 1 for a dog breed (a tensor of the same shape)."""
    dog = torch.tensor((cv.breeds().species == "dog").values, dtype=torch.long)
    return dog[torch.as_tensor(breeds)]


@torch.no_grad()
def evaluate(model, loader, dev=None):
    """(accuracy, predicted classes, true classes, logits) of model on every batch of loader, in eval mode."""
    dev = dev or cv.device()
    model.eval()
    logits, ys = [], []
    for x, y in loader:
        logits.append(model(x.to(dev)).float().cpu())
        ys.append(y)
    logits, ys = torch.cat(logits), torch.cat(ys)
    pred = logits.argmax(1)
    return (pred == ys).float().mean().item(), pred, ys, logits


def fit(model, train, val, epochs, lr=2e-3, wd=0.05, smoothing=0.0, mix=None, groups=None, dev=None, log=True):
    """Train model on the loader train for `epochs` epochs and measure it on val after each. AdamW (weight decay
    wd on weights, none on biases and batch-norm numbers), the rate rising linearly over the first epoch to lr,
    then falling to 0 by a cosine. smoothing: label smoothing of the cross-entropy. mix(x, y) -> (x, y_a, y_b,
    lam): mixes the images of a batch (Lab 5); the loss is then lam CE(y_a) + (1 - lam) CE(y_b). groups: a list of
    (parameters, rate multiplier) instead of one rate for all (Lab 6). Returns a dict of lists: loss, val_acc,
    seconds per epoch."""
    dev = dev or cv.device()
    model.to(dev)
    if groups is None:
        groups = [(list(model.parameters()), 1.0)]
    pg = []
    for params, mult in groups:
        params = [p for p in params if p.requires_grad]
        pg.append(dict(params=[p for p in params if p.ndim > 1], weight_decay=wd, mult=mult))
        pg.append(dict(params=[p for p in params if p.ndim <= 1], weight_decay=0.0, mult=mult))
    opt = torch.optim.AdamW([g for g in pg if g["params"]], lr=lr)
    total = epochs * len(train)
    warm = len(train)
    hist = dict(loss=[], val_acc=[], seconds=[])
    step = 0
    for ep in range(1, epochs + 1):
        model.train()
        t0 = time.perf_counter()
        tot, n = 0.0, 0
        for x, y in train:
            f = step / warm if step < warm else 0.5 * (1 + math.cos(math.pi * (step - warm) / max(1, total - warm)))
            for g in opt.param_groups:
                g["lr"] = lr * g["mult"] * f
            x, y = x.to(dev), y.to(dev)
            if mix is not None:
                x, ya, yb, lam = mix(x, y)
                out = model(x)
                loss = lam * F.cross_entropy(out, ya, label_smoothing=smoothing) + \
                    (1 - lam) * F.cross_entropy(out, yb, label_smoothing=smoothing)
            else:
                loss = F.cross_entropy(model(x), y, label_smoothing=smoothing)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tot += loss.item() * len(x)
            n += len(x)
            step += 1
        sec = time.perf_counter() - t0
        acc = evaluate(model, val, dev)[0]
        hist["loss"].append(tot / n)
        hist["val_acc"].append(acc)
        hist["seconds"].append(sec)
        if log:
            print("epoch %2d  loss %.3f  val accuracy %.3f  %.0f s" % (ep, tot / n, acc, sec), flush=True)
    return hist
