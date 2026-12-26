"""blackbox.py (Lab 3): attacks by an attacker who cannot see the target's weights.

Three kinds of access, from most to least:
    transfer      no queries at all: attack a surrogate network of one's own and hope the images fool the target
    scores        the service returns the probabilities: estimate the gradient from them (NES)
    labels        the service returns only the label: search for the nearest point of another class (RayS)
A service that is attacked through queries can also watch its queries: the last part detects an attack by the
similarity of a client's queries to one another (stateful detection).

    mi_fgsm(model, x, y, eps, steps, mu)          iterative FGSM with momentum (Dong and colleagues, 2018)
    margin_from_probs(p, y)                       the margin log p_y - max_{j != y} log p_j from probabilities
    nes_grad(score, x, y, sigma, n, gen)          the gradient of the margin estimated from 2n queries
                                                  (Ilyas and colleagues, 2018)
    nes_attack(score, x, y, eps, alpha, steps, sigma, n, gen)   PGD with estimated gradients; queries counted
    boundary_radius(label, x, y, d, r_hi, tol)    the distance along a sign direction d at which the label changes
    rays(label, x, y, budget)                     the hard-label attack RayS (Chen and Gu, 2020), simplified
    QueryDetector(window, k, threshold)           flags a query too close to the client's earlier queries
                                                  (Chen, Carlini and Wagner, 2020)
"""
import numpy as np
import torch
import torch.nn.functional as F


def mi_fgsm(model, x, y, eps, steps=10, mu=1.0):
    """steps steps of size eps/steps along the sign of an accumulated gradient g <- mu g + grad / ||grad||_1 (the
    L1 norm of each image's gradient), kept within eps of x (L-infinity) and in [0, 1]."""
    # TODO 3.1: Momentum for transfer
    raise NotImplementedError("TODO 3.1")


def margin_from_probs(p, y):
    """p: (B, 10) probabilities. log p_y - max over j != y of log p_j, which is the logit margin z_y - max z_j
    (the softmax keeps differences of logits). Probabilities of 0 are raised to 1e-12 first."""
    # TODO 3.2: The margin from probabilities
    raise NotImplementedError("TODO 3.2")


def nes_grad(score, x, y, sigma, n, gen):
    """score(x) -> probabilities of a batch, through the service (each image is one query). Antithetic NES: draw n
    directions u ~ N(0, I) per image; the estimate is the mean over them of
        (m(x + sigma u) - m(x - sigma u)) / (2 sigma) * u,
    where m is the margin from probabilities. Returns (the estimate, the number of queries used per image = 2n)."""
    # TODO 3.3: The NES estimate of the gradient
    raise NotImplementedError("TODO 3.3")


def nes_attack(score, x, y, eps, alpha, steps, sigma=0.01, n=25, gen=None):
    """Untargeted L-infinity PGD that lowers the margin with NES estimates. An image stops (and its queries stop
    being counted) as soon as one query of its current point shows a wrong class. Returns (adversarial images,
    queries used per image as a LongTensor, success per image as a BoolTensor)."""
    # TODO 3.4: PGD with estimated gradients
    raise NotImplementedError("TODO 3.4")


def boundary_radius(label, x, y, d, r_hi, tol=1e-3):
    """x: one image (1, 28, 28); d: a direction of signs (+1 or -1 per pixel). The smallest r in [0, r_hi] such
    that the label of clip(x + r d, 0, 1) is not y, to within tol, by bisection; float("inf") if even r_hi keeps
    the label. Returns (r, queries)."""
    # TODO 3.5: Bisection along a direction
    raise NotImplementedError("TODO 3.5")


def rays(label, x, y, budget=1000, r_max=1.0, tol=1e-3, gen=None):
    """A simplified RayS: search over sign directions d. Start with d = all +1 and r = boundary_radius (if the label
    does not change along it even at r_max, try up to 20 random sign directions drawn from gen). Then, for
    blocks of the image in a fixed order (the whole image, its halves, quarters, ... down to single pixels, then
    again), flip the signs of one block; spend one query to test whether x + r d is already of another class at
    the current radius r; if so, it is a better direction: keep it and shrink r by bisection between 0 and r. Stop
    after `budget` queries. Returns (adversarial image or None, r, queries)."""
    # TODO 3.6: RayS
    raise NotImplementedError("TODO 3.6")


class QueryDetector:
    """Keeps, for one client, the last `window` queries as feature vectors (the image averaged over 4 x 4 blocks:
    49 numbers). A new query is flagged when the mean L2 distance to its k nearest stored queries is below the
    threshold. The query is stored whether flagged or not."""

    def __init__(self, window=1000, k=10, threshold=0.5):
        self.window, self.k, self.threshold = window, k, threshold
        self.buf = []

    @staticmethod
    def feature(x):
        return F.avg_pool2d(x.view(1, 1, 28, 28), 4).flatten()

    def score(self, x):
        """The mean distance from x to its k nearest stored queries (inf if fewer than k are stored)."""
        # TODO 3.7: The detector's score
        raise NotImplementedError("TODO 3.7")

    def check(self, x):
        s = self.score(x)
        self.buf.append(self.feature(x))
        if len(self.buf) > self.window:
            self.buf.pop(0)
        return s < self.threshold
