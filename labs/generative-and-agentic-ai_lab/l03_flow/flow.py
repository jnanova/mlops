"""flow.py (Lab 3): a normalising flow (RealNVP, Dinh, Sohl-Dickstein and Bengio, 2017) for points in the plane,
and three measures of a generator's samples: the Frechet distance (Heusel and colleagues, 2017), precision and
recall by nearest neighbours (Kynkaanniemi and colleagues, 2019), and distances to the training set.

A flow is an invertible map f from data x to a latent z with a simple density p(z) = N(0, I); by the change of
variables, log p(x) = log p(z) + log |det df/dx|. Each coupling layer keeps one coordinate (selected by a mask) and
moves the other by an affine map whose scale and shift depend on the kept one, so its inverse and its
log-determinant are cheap.

    AffineCoupling(mask, hidden)      one layer: forward(x) -> (y, logdet), inverse(y) -> x
    RealNVP(layers, hidden)           layers alternating masks: log_prob(x) and sample(n, gen)
    frechet(f1, f2)                   the Frechet distance between Gaussians fitted to two sets of features
    pairwise(a, b)                    the matrix of distances between the rows of a and b                  (given)
    precision_recall(real, fake, k)   the share of fake points inside the real manifold, and of real points inside
                                      the fake manifold, each manifold being the union of k-NN balls
    nearest_distance(a, b)            for each row of a, the Euclidean distance to its nearest row of b
"""
import math

import numpy as np
import torch
from torch import nn


class AffineCoupling(nn.Module):
    """mask: a tensor of 0/1 of length 2 (1 = kept). s and t are computed by one small network from the kept part;
    s is squashed by tanh so that the scale exp(s) stays between e^-1 and e^1 at the start of training."""

    def __init__(self, mask, hidden=64):
        super().__init__()
        self.register_buffer("mask", mask.float())
        self.net = nn.Sequential(nn.Linear(2, hidden), nn.ReLU(), nn.Linear(hidden, hidden), nn.ReLU(),
                                 nn.Linear(hidden, 4))

    def st(self, xk):
        s, t = self.net(xk).chunk(2, dim=1)
        return torch.tanh(s), t

    def forward(self, x):
        """y = m * x + (1 - m) * (x * exp(s) + t) with s, t from m * x; logdet = sum over moved coordinates of s.
        Returns (y, logdet) with logdet of shape (B,)."""
        # TODO 3.1: The forward map and its log-determinant
        raise NotImplementedError("TODO 3.1")

    def inverse(self, y):
        """The inverse map: the kept part is y's own, so s and t can be computed again from it."""
        # TODO 3.2: The inverse
        raise NotImplementedError("TODO 3.2")


class RealNVP(nn.Module):
    def __init__(self, layers=8, hidden=64):
        super().__init__()
        masks = [torch.tensor([1, 0]) if i % 2 == 0 else torch.tensor([0, 1]) for i in range(layers)]
        self.layers = nn.ModuleList([AffineCoupling(m, hidden) for m in masks])

    def log_prob(self, x):
        """Pass x through every layer, adding the log-determinants; then log N(z; 0, I) + the sum. Returns (B,)."""
        # TODO 3.3: The exact log-likelihood
        raise NotImplementedError("TODO 3.3")

    def sample(self, n, gen=None):
        """Draw z ~ N(0, I) (from gen) and run the layers' inverses in reverse order."""
        # TODO 3.4: Sampling
        raise NotImplementedError("TODO 3.4")


def frechet(f1, f2):
    """f1 (N1, k), f2 (N2, k): |m1 - m2|^2 + tr(C1) + tr(C2) - 2 tr((C1^1/2 C2 C1^1/2)^1/2), with the square
    roots of the symmetric matrices taken from their eigenvalues (negative rounding errors clipped to 0)."""
    # TODO 3.5: The Frechet distance
    raise NotImplementedError("TODO 3.5")


def pairwise(a, b):
    """The matrix of Euclidean distances between the rows of a and of b, from |a|^2 + |b|^2 - 2 a.b."""
    d2 = (a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None, :] - 2 * a @ b.T
    return np.sqrt(np.maximum(d2, 0))


def _knn_radius(f, k):
    return np.sort(pairwise(f, f), axis=1)[:, k]       # column 0 is the point itself


def precision_recall(real, fake, k=3):
    """Each set's manifold is the union of balls around its points, of radius the distance to the point's k-th
    nearest neighbour in the same set. Precision: the share of fake points inside the real manifold; recall: the
    share of real points inside the fake manifold. Returns (precision, recall)."""
    # TODO 3.6: Precision and recall
    raise NotImplementedError("TODO 3.6")


def nearest_distance(a, b, batch=500):
    """a (Na, k), b (Nb, k): for each row of a, the Euclidean distance to its nearest row of b. Batched so that the
    matrix of distances never holds more than batch x Nb numbers."""
    # TODO 3.7: Distances to the nearest neighbour
    raise NotImplementedError("TODO 3.7")
