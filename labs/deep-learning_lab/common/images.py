"""images.py: Fashion-MNIST as the networks of the lab take it, given from Lab 3 on (you write normalise and the
loaders yourself in Lab 3, steps 3.1 and 3.2).

    MEAN, STD                  the mean and standard deviation of the pixels of the 50,000 training images, on the
                               scale 0 to 1 (computed once; Lab 3 computes them again)
    normalise(x)               uint8 N x 28 x 28 -> float32 N x 1 x 28 x 28, (x / 255 - MEAN) / STD
    loaders(batch, n_train=None, seed=0, train_shuffle=True, classes=None)
                               (train, val) DataLoaders of normalised images; n_train keeps the first n_train of a
                               fixed random order of the training images (balanced within one image per class);
                               classes keeps only those classes, renumbered 0, 1, ...
    balanced(y, per_class, seed)  indices of per_class examples of every class of y, in a fixed random order
    shift_flip(x, max_shift, gen)   augmentation: each image moved by up to max_shift pixels and mirrored with
                               probability 1/2 (you write it in Lab 5, step 5.2)
    Augmented(loader, gen)     the batches of loader, augmented with shift_flip (Lab 5, step 5.3)
    show_grid(ax, x, n_cols)   draws images (uint8 or normalised) as one grid on a matplotlib Axes
"""
import os
import sys

import torch
from torch.utils.data import DataLoader, TensorDataset

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dl  # noqa: E402

MEAN, STD = 0.2855, 0.3528


def normalise(x):
    return ((x.float() / 255.0 - MEAN) / STD).unsqueeze(1)


def balanced(y, per_class, seed=0):
    g = torch.Generator().manual_seed(seed)
    idx = []
    for c in torch.unique(y).tolist():
        where = torch.nonzero(y == c).flatten()
        idx.append(where[torch.randperm(len(where), generator=g)[:per_class]])
    idx = torch.cat(idx)
    return idx[torch.randperm(len(idx), generator=g)]


def _keep(x, y, classes):
    if classes is None:
        return x, y
    m = torch.zeros_like(y, dtype=torch.bool)
    new = torch.full_like(y, -1)
    for i, c in enumerate(classes):
        m |= y == c
        new[y == c] = i
    return x[m], new[m]


def loaders(batch=128, n_train=None, seed=0, train_shuffle=True, classes=None):
    xt, yt = _keep(*dl.fashion("train"), classes)
    xv, yv = _keep(*dl.fashion("val"), classes)
    if n_train is not None:
        k = len(torch.unique(yt))
        idx = balanced(yt, n_train // k, seed)
        xt, yt = xt[idx], yt[idx]
    g = torch.Generator().manual_seed(seed)
    tr = DataLoader(TensorDataset(normalise(xt), yt), batch_size=batch, shuffle=train_shuffle, generator=g)
    va = DataLoader(TensorDataset(normalise(xv), yv), batch_size=512)
    return tr, va


def shift_flip(x, max_shift=2, gen=None):
    n, _, h, w = x.shape
    s = max_shift
    padded = torch.nn.functional.pad(x, (s, s, s, s), mode="constant", value=float(x.min()))
    d = torch.randint(0, 2 * s + 1, (n, 2), generator=gen)
    out = torch.stack([padded[i, :, d[i, 0]:d[i, 0] + h, d[i, 1]:d[i, 1] + w] for i in range(n)])
    flip = torch.rand(n, generator=gen) < 0.5
    out[flip] = out[flip].flip(-1)
    return out


class Augmented:
    def __init__(self, loader, gen, max_shift=2):
        self.loader, self.gen, self.max_shift = loader, gen, max_shift

    def __iter__(self):
        for x, y in self.loader:
            yield shift_flip(x, self.max_shift, self.gen), y

    def __len__(self):
        return len(self.loader)


def show_grid(ax, x, n_cols=10):
    x = x.detach().float().cpu()
    if x.dim() == 4:
        x = x[:, 0]
    if x.max() > 2:
        x = x / 255.0
    n = len(x)
    rows = (n + n_cols - 1) // n_cols
    canvas = torch.ones(rows * 30, n_cols * 30) * x.min()
    for i in range(n):
        r, c = divmod(i, n_cols)
        canvas[r * 30 + 1:r * 30 + 29, c * 30 + 1:c * 30 + 29] = x[i]
    ax.imshow(canvas.numpy(), cmap="gray_r")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.grid(False)
