"""transfer.py (Lab 6): using a network trained on one task (Nette-20, 20 classes of ImageNet) for another (the 37
pet breeds), and measuring the result honestly.

    extract(model, loader)                      the 256 numbers the backbone gives each image, and the labels
    linear_probe(X, y, num_classes, ...)        a linear layer trained on fixed features
    body_and_head(model, body_mult)             the parameter groups of fine-tuning: the body at a smaller rate
    ece(probs, labels, bins)                    the expected calibration error
    fit_temperature(logits, labels)             the temperature T that makes softmax(logits / T) best calibrated
    corrupt(x, kind, severity)                  a common corruption of images in [0, 1]: noise, blur, contrast, jpeg
    occlusion_map(model, x, cls, patch, stride) how much the class probability drops when a patch is greyed out
"""
import math
import os
import sys

import torch
import torch.nn.functional as F
import torchvision.transforms.v2.functional as TF

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import cv  # noqa: E402


@torch.no_grad()
def extract(model, loader, dev=None):
    """Run model.embed on every batch of loader in eval mode, without gradients. Return (X, y): X (N, D) float32
    on the CPU, y (N,) the labels, in the order of the loader."""
    # TODO 6.1: Features from the backbone
    raise NotImplementedError("TODO 6.1")


def linear_probe(X, y, num_classes, steps=300, lr=0.05, wd=1e-3, seed=0):
    """Train nn.Linear(D, num_classes) on the fixed features X (N, D): first standardise each feature by the mean
    and standard deviation of X (computed here, from the training features only), then full-batch training: AdamW
    (lr, weight_decay wd) on the cross-entropy, `steps` steps over all of X at once. torch.manual_seed(seed) before
    making the layer. Return (layer, mean, std): a new image's features f give scores layer((f - mean) / std)."""
    # TODO 6.2: A linear probe
    raise NotImplementedError("TODO 6.2")


def body_and_head(model, body_mult=0.1):
    """For pets_given.fit(groups=...): [(the parameters of model.head, 1.0), (all the other parameters, body_mult)].
    The new head starts from random numbers and must move far; the body only needs to adapt."""
    # TODO 6.3: A smaller rate for the body
    raise NotImplementedError("TODO 6.3")


def ece(probs, labels, bins=15):
    """probs (N, K) rows summing to 1, labels (N,). Each prediction has a confidence (its largest probability) and is
    right or wrong. Cut [0, 1] into `bins` equal bins of confidence (a confidence c goes to bin min(int(c bins),
    bins - 1)); in each bin compare the mean confidence with the accuracy. ECE = the sum over the bins of
    (number in the bin / N) |accuracy - mean confidence|. Return a float."""
    # TODO 6.4: The expected calibration error
    raise NotImplementedError("TODO 6.4")


def fit_temperature(logits, labels, steps=200):
    """The temperature T > 0 that minimises the cross-entropy of softmax(logits / T) on (logits, labels): optimise
    t = log T (so that T stays positive) from t = 0 with torch.optim.Adam(lr 0.05) for `steps` steps on all the
    logits at once. Return T as a float. (T > 1 softens over-confident scores; the predicted class never changes.)"""
    # TODO 6.5: Temperature scaling
    raise NotImplementedError("TODO 6.5")


SEVERITY = {"noise": (0.04, 0.08, 0.16), "blur": (0.7, 1.4, 2.8), "contrast": (0.6, 0.4, 0.2),
            "jpeg": (30, 12, 5)}


def corrupt(x, kind, severity, g=None):
    """x: images (N, 3, H, W) float in [0, 1]; severity 1, 2 or 3 picks the number s = SEVERITY[kind][severity - 1].
    noise: add Gaussian noise of standard deviation s (torch.randn(x.shape, generator=g)), clip to [0, 1];
    blur: TF.gaussian_blur with sigma s and kernel size 2 ceil(3 s) + 1;
    contrast: (x - the mean of each image) s + that mean;
    jpeg: each image as uint8 through cv.jpeg(image, s), a JPEG file of quality s written and read back in
          memory, then back to [0, 1].
    Return float images in [0, 1] of the same shape."""
    # TODO 6.6: Common corruptions
    raise NotImplementedError("TODO 6.6")


@torch.no_grad()
def occlusion_map(model, x, cls, patch=16, stride=8, batch=64):
    """x: ONE normalised image (3, H, W). For each position (top, left) on a grid of step `stride` where a patch of
    patch x patch fits, set that square of x to 0 (after normalisation, 0 is the mean colour: grey) and measure the
    probability of class cls. Return the map (rows, cols) of p(cls | x) - p(cls | x occluded): large where the
    network looks. Feed the occluded copies through the model in batches of `batch`."""
    # TODO 6.7: An occlusion map
    raise NotImplementedError("TODO 6.7")
