"""seg_given.py: given. The solution of l10_dense/dense.py (Lab 10), for the sessions that come after it.
Do not edit: tools/make_common.py writes this file from the lab's solution."""

# dense.py (Lab 10): measures and layers for predicting a class at every pixel.
#
#     confusion(pred, target, K, ignore)      the K x K confusion matrix of the labelled pixels
#     seg_metrics(conf)                       pixel accuracy, IoU and Dice of each class, and their means
#     transposed_conv(x, w, stride, padding)  a transposed convolution, written as a scatter of the kernel
#     bilinear_kernel(c, factor)              the fixed kernel with which a transposed convolution upsamples bilinearly
#     FCNHead(K)                              the course backbone, a 3 x 3 and a 1 x 1 convolution at stride 16, and a
#                                             bilinear upsampling back to the input's size
#     SegData(split, size, train)             pet images with their masks (0 background, 1 pet, 255 border)
#     fit_seg(model, train, val, epochs, ...) training for segmentation (AdamW, warm-up and cosine, a smaller rate for
#                                             the backbone), measured by mIoU after each epoch
#     evaluate_seg(model, loader)             the confusion matrix and the measures on a loader
# Masks: int64 tensors (H, W) of class numbers; the border of a trimap is IGNORE = 255: no loss, no measure.
import os
import sys

import torch
import torch.nn.functional as F
from torch import nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import cv  # noqa: E402
import geometry_given as G  # noqa: E402

IGNORE = cv.IGNORE


def confusion(pred, target, num_classes, ignore=IGNORE):
    """pred, target: int tensors of the same shape (any number of images). conf[t, p] counts the pixels of true class
    t predicted as p; the pixels whose target is `ignore` are left out. One torch.bincount of t K + p, no loop."""
    keep = target != ignore
    t, p = target[keep].long(), pred[keep].long()
    return torch.bincount(t * num_classes + p, minlength=num_classes ** 2).view(num_classes, num_classes)


def seg_metrics(conf):
    """From a confusion matrix: pixel accuracy (the diagonal over all); for each class c, IoU = TP / (TP + FP + FN)
    and Dice = 2 TP / (2 TP + FP + FN), where TP = conf[c, c], FN = the rest of row c, FP = the rest of column c
    (nan for a class that is neither present nor predicted); mIoU and mDice, the means over the classes that are not
    nan. Return a dict: acc, iou (K,), dice (K,), miou, mdice."""
    conf = conf.double()
    tp = conf.diagonal()
    fn = conf.sum(1) - tp
    fp = conf.sum(0) - tp
    iou = tp / (tp + fp + fn)
    dice = 2 * tp / (2 * tp + fp + fn)
    return dict(acc=(tp.sum() / conf.sum()).item(), iou=iou, dice=dice, miou=iou[~iou.isnan()].mean().item(),
                mdice=dice[~dice.isnan()].mean().item())


def transposed_conv(x, w, stride=2, padding=0):
    """x (N, Cin, H, W); w (Cin, Cout, k, k) (nn.ConvTranspose2d's layout). Every input pixel (i, j) "paints" its
    kernel, scaled by its value, onto the output with its top-left corner at (i stride, j stride): the output, before
    cropping, is ((H - 1) stride + k) x ((W - 1) stride + k); then `padding` rows and columns are cut from each side.
    Loop over the k x k kernel positions (not over the pixels): kernel position (a, b) adds einsum("nchw,cd->ndhw",
    x, w[:, :, a, b]) to the output rows a, a + stride, ... and columns b, b + stride, .... Equals
    F.conv_transpose2d(x, w, stride=stride, padding=padding)."""
    N, C, H, W = x.shape
    k = w.shape[-1]
    out = x.new_zeros(N, w.shape[1], (H - 1) * stride + k, (W - 1) * stride + k)
    for a in range(k):
        for b in range(k):
            out[:, :, a:a + (H - 1) * stride + 1:stride, b:b + (W - 1) * stride + 1:stride] += \
                torch.einsum("nchw,cd->ndhw", x, w[:, :, a, b])
    if padding:
        out = out[:, :, padding:-padding, padding:-padding]
    return out


def bilinear_kernel(channels, factor):
    """The (channels, channels, k, k) weight, k = 2 factor - factor % 2, with which a transposed convolution of
    stride factor and padding factor // 2 upsamples each channel on its own by bilinear interpolation (FCN's initial
    upsampling): the outer product of the 1-D "tent" t(i) = 1 - |i - centre| / factor (centre = factor - 1 when k is
    odd, factor - 0.5 when it is even) for channel c to channel c, and 0 between different channels."""
    k = 2 * factor - factor % 2
    centre = factor - 1 if k % 2 == 1 else factor - 0.5
    t = 1 - (torch.arange(k, dtype=torch.float32) - centre).abs() / factor
    w = torch.zeros(channels, channels, k, k)
    w[range(channels), range(channels)] = torch.outer(t, t)
    return w


class FCNHead(nn.Module):
    """A fully convolutional network on ResNetS: the last stage (256 maps at stride 16), a 3 x 3 convolution to 128
    channels with batch norm and ReLU, dropout 0.1, a 1 x 1 convolution to K class scores, and a bilinear upsampling
    of the scores to the input's size."""

    def __init__(self, num_classes=2, backbone=None):
        super().__init__()
        self.backbone = backbone if backbone is not None else cv.ResNetS(20)
        self.backbone.head = nn.Identity()
        self.conv = nn.Sequential(nn.Conv2d(256, 128, 3, padding=1, bias=False), nn.BatchNorm2d(128),
                                  nn.ReLU(inplace=True), nn.Dropout2d(0.1))
        self.classify = nn.Conv2d(128, num_classes, 1)

    def forward(self, x):
        """Return the scores (N, K, H, W) of x (N, 3, H, W): features(x)[-1], conv, classify, then F.interpolate to
        (H, W), bilinear, align_corners=False."""
        f = self.backbone.features(x)[-1]
        return F.interpolate(self.classify(self.conv(f)), size=x.shape[-2:], mode="bilinear", align_corners=False)


class SegData(torch.utils.data.Dataset):
    """The pet images of a split with their masks, size x size. Training: geometry_given.random_augment (Lab 3: a random
    resized crop, a flip, brightness and contrast, the mask moved with the image); otherwise the centre square,
    resized (bilinear for the image, nearest for the mask). The 14 images whose trimap has no pet pixel (a labelling
    error) are left out. Items: (normalised image (3, size, size), mask (size, size) int64)."""

    def __init__(self, split, size=128, train=False, limit=None):
        df = cv.pets(split)
        df = df[df.pet_parts > 0]
        self.names = df.name.tolist()[:limit]
        self.size, self.train = size, train

    def __len__(self):
        return len(self.names)

    def __getitem__(self, k):
        img = cv.read_image(self.names[k]).float() / 255
        mask = cv.read_mask(self.names[k])
        if self.train:
            x, _, m, _ = G.random_augment(img, torch.zeros(0, 4), mask, None, (self.size, self.size))
        else:
            _, H, W = img.shape
            s = min(H, W)
            x, _, m, _ = G.resized_crop(img, torch.zeros(0, 4), mask, ((H - s) // 2, (W - s) // 2, s, s),
                                        (self.size, self.size))
        return cv.normalise(x), m


@torch.no_grad()
def evaluate_seg(model, loader, num_classes=2, dev=None):
    """(seg_metrics of all the pixels of loader, the confusion matrix)."""
    dev = dev or cv.device()
    model.eval()
    conf = torch.zeros(num_classes, num_classes, dtype=torch.long)
    for x, m in loader:
        conf += confusion(model(x.to(dev)).argmax(1).cpu(), m, num_classes)
    return seg_metrics(conf), conf


def fit_seg(model, train, val, epochs, lr=1e-3, body_mult=0.1, wd=1e-4, loss_fn=None, dev=None, log=True):
    """Train a segmentation model whose backbone is model.backbone: AdamW, the backbone at body_mult of the rate,
    one warm-up epoch then a cosine to 0. loss_fn(logits, masks) defaults to the cross-entropy with ignore_index
    IGNORE. Prints the training loss and the validation mIoU after each epoch; returns the list of mIoU."""
    import math
    import time
    dev = dev or cv.device()
    model.to(dev)
    loss_fn = loss_fn or (lambda z, m: F.cross_entropy(z, m, ignore_index=IGNORE))
    body = list(model.backbone.parameters())
    ids = {id(p) for p in body}
    opt = torch.optim.AdamW([dict(params=body, lr=lr * body_mult, mult=body_mult),
                             dict(params=[p for p in model.parameters() if id(p) not in ids], lr=lr, mult=1.0)],
                            weight_decay=wd)
    total, warm, step, hist = epochs * len(train), len(train), 0, []
    for ep in range(1, epochs + 1):
        model.train()
        t0, tot, n = time.perf_counter(), 0.0, 0
        for x, m in train:
            f = step / warm if step < warm else 0.5 * (1 + math.cos(math.pi * (step - warm) / max(1, total - warm)))
            for g in opt.param_groups:
                g["lr"] = lr * g["mult"] * f
            loss = loss_fn(model(x.to(dev)), m.to(dev))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tot, n, step = tot + loss.item(), n + 1, step + 1
        r = evaluate_seg(model, val, dev=dev)[0]
        hist.append(r["miou"])
        if log:
            print("epoch %d  loss %.3f  val mIoU %.3f  %.0f s" % (ep, tot / n, r["miou"], time.perf_counter() - t0),
                  flush=True)
    return hist
