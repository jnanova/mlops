"""recipes.py (Lab 5): mixing images and softening labels, three of the regularisers of modern training recipes.

    mixup(x, y, alpha)       blend each image with another of the batch (Zhang and others, 2018)
    cutmix(x, y, alpha)      paste a rectangle of another image of the batch (Yun and others, 2019)
    smoothed_ce(logits, y, eps)   cross-entropy against labels smoothed to 1 - eps + eps / K and eps / K
    mix_either(x, y)         mixup or CutMix, each half the time (as the timm library does)
x is a batch (N, C, H, W); y the classes (N,). mixup and cutmix return (mixed x, y, y of the partners, lam): the
loss is then lam CE(y) + (1 - lam) CE(y of the partners).
"""
import torch
import torch.nn.functional as F


def mixup(x, y, alpha=0.2):
    """lam from Beta(alpha, alpha) (torch.distributions.Beta(...).sample(): one number for the batch); the partners
    perm = torch.randperm(N) (drawn AFTER lam); return (lam x + (1 - lam) x[perm], y, y[perm], lam as a float)."""
    # TODO 5.5: Mixup
    raise NotImplementedError("TODO 5.5")


def cutmix(x, y, alpha=1.0):
    """lam0 from Beta(alpha, alpha), then perm = torch.randperm(N), as in mixup. A rectangle of height
    int(H sqrt(1 - lam0)) and width int(W sqrt(1 - lam0)) (so its area is about 1 - lam0 of the image), centred
    at a row cy = torch.randint(H, (1,)) and a column cx = torch.randint(W, (1,)) drawn in that order, cut to the
    image: rows max(cy - h // 2, 0) to min(cy + h // 2, H) (the end not included), and the same for the columns.
    Copy that rectangle of x[perm] into a copy of x. lam = 1 - (the rectangle's area after cutting) / (H W): the
    share of the image that is still the first image. Return (the mixed x, y, y[perm], lam as a float)."""
    # TODO 5.6: CutMix
    raise NotImplementedError("TODO 5.6")


def smoothed_ce(logits, y, eps=0.1):
    """The mean over the batch of the cross-entropy against the smoothed label: the true class gets 1 - eps + eps / K
    and every other class eps / K (the one-hot label times 1 - eps, plus eps / K everywhere). Written with
    F.log_softmax: it must equal F.cross_entropy(logits, y, label_smoothing=eps)."""
    # TODO 5.7: Label smoothing by hand
    raise NotImplementedError("TODO 5.7")


def mix_either(x, y):
    """mixup (alpha 0.2) or CutMix (alpha 1.0), chosen by a fair coin for each batch."""
    return mixup(x, y, 0.2) if torch.rand(1).item() < 0.5 else cutmix(x, y, 1.0)
