"""selfsup.py (Lab 14): learning features without labels, and measuring features by the neighbours they give.

    two_views(img, size)               two random augmentations of one image (crop, flip, colour, grey)
    nt_xent(z1, z2, tau)               SimCLR's loss: each view must pick out its partner among 2N - 1 others
    knn_predict(Xtr, ytr, X, k, T)     classes by a weighted vote of the k nearest training features (cosine)
    recall_at_k(E, y, ks)              for each item, is one of its k nearest neighbours of the same class?
    triplet_loss(E, y, margin, mining) the triplet loss over all the triplets of a batch, or each anchor's hardest
"""
import os
import sys

import torch
import torch.nn.functional as F
import torchvision.transforms.v2.functional as TF

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from geometry_given import random_crop_params  # noqa: E402


def _view(img, size):
    _, H, W = img.shape
    top, left, h, w = random_crop_params(H, W, None, (0.2, 1.0))
    x = F.interpolate(img[None, :, top:top + h, left:left + w], size=(size, size), mode="bilinear",
                      align_corners=False, antialias=True)[0]
    if torch.rand(1).item() < 0.5:
        x = x.flip(-1)
    if torch.rand(1).item() < 0.8:
        b, c, s = (1 + 0.8 * (torch.rand(3) - 0.5)).tolist()
        x = TF.adjust_saturation(TF.adjust_contrast(TF.adjust_brightness(x, b), c), s)
    if torch.rand(1).item() < 0.2:
        x = TF.rgb_to_grayscale(x, 3)
    return x.clamp(0, 1)


def two_views(img, size=64):
    """img: float (3, H, W) in [0, 1]. Return two independent random views, each from _view: a random crop of 20 to
    100 per cent of the image resized to size x size; a flip half the time; with probability 0.8 brightness, contrast
    and saturation each multiplied by a factor in [0.6, 1.4]; grey with probability 0.2. The draws come from PyTorch's
    global generator, in that order."""
    # TODO 14.1: Two views of one image
    raise NotImplementedError("TODO 14.1")


def nt_xent(z1, z2, tau=0.2):
    """z1, z2 (N, D): the embeddings of the two views of N images. Normalise each row to length 1; stack them into
    Z (2N, D) (all z1 first); S = Z Z^T / tau, with the diagonal (each view with itself) set to -inf. For row i the
    right answer is its partner (i + N for i < N, i - N after): the loss is the cross-entropy of the rows of S
    against the partners, averaged over the 2N rows."""
    # TODO 14.2: The NT-Xent loss
    raise NotImplementedError("TODO 14.2")


def knn_predict(Xtr, ytr, X, k=20, T=0.07, num_classes=None):
    """Normalise the rows of Xtr (n, D) and X (m, D); for each row of X take its k most similar training rows (cosine
    similarity s); each votes for its class with weight exp(s / T). Return the class with the largest total, (m,)."""
    # TODO 14.3: k nearest neighbours
    raise NotImplementedError("TODO 14.3")


def recall_at_k(E, y, ks=(1, 5)):
    """E (n, D) embeddings, y (n,) classes. For each item, its neighbours by cosine similarity, itself left out
    (set its own similarity to -inf). recall@k = the share of items with at least one item of their own class among
    their k nearest. Return a dict {k: recall}."""
    # TODO 14.4: Recall at k
    raise NotImplementedError("TODO 14.4")


def triplet_loss(E, y, margin=0.2, mining="all"):
    """E (n, D) (normalise the rows first), y (n,). Distances d = |e_i - e_j| (torch.cdist). A triplet (a, p, q) has
    an anchor a, a positive p of its class (p != a) and a negative q of another class; its loss is
    max(0, d[a, p] - d[a, q] + margin).
    mining="all": every triplet of the batch counts; the loss is their sum divided by the number of triplets whose
    loss is above zero (the active ones; divide by 1 if there are none).
    mining="hard": each anchor keeps only its hardest positive (the largest d) and its hardest negative (the smallest
    d); the loss is the mean of max(0, d_pos - d_neg + margin) over the anchors that have both.
    (Hermans, Beyer and Leibe, 2017, call these "batch all" and "batch hard".)"""
    # TODO 14.5: The triplet loss, with all triplets or the hardest
    raise NotImplementedError("TODO 14.5")
