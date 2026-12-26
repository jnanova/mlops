"""certify.py (Lab 5): proofs that no attack within a budget can change a decision.

A certificate for an image x and a budget eps is a proof that every x' with ||x' - x|| <= eps gets the same class.
An attack that fails proves nothing; a certificate is a guarantee, but it may be loose: it may fail to certify
images that are in fact robust.

Interval bound propagation (IBP; Gowal and colleagues, 2018) for L-infinity: carry, through each layer, a lower and
an upper bound on every value over the whole box [x - eps, x + eps]. Randomised smoothing (Cohen, Rosenfeld and
Kolter, 2019) for L2: classify many noisy copies x + N(0, sigma^2 I); the smoothed classifier's majority class
cannot change within radius sigma * Phi^-1(p_A), where p_A is a lower bound on the probability of that class.

    MLP(sizes)                                   a fully connected ReLU network on flattened images         (given)
    interval_linear(layer, lo, hi)               bounds after a linear layer, in centre-and-radius form
    ibp_bounds(mlp, x, eps)                      bounds on the logits over the L-infinity box
    ibp_certified(mlp, x, y, eps)                True where the lower bound of the true logit beats the upper
                                                 bound of every other logit
    ibp_loss(mlp, x, y, eps, kappa)              kappa * cross-entropy + (1 - kappa) * cross-entropy of the worst
                                                 logits that the bounds allow
    cp_lower(k, n, alpha)                        the Clopper-Pearson lower bound of a proportion
    smooth_counts(model, x, sigma, n, gen)       the class counts of n noisy copies of one image
    smooth_predict(model, x, sigma, n, alpha, gen)    the smoothed prediction, or -1 to abstain
    smooth_certify(model, x, sigma, n0, n, alpha, gen)  (class, certified L2 radius), or (-1, 0.0)
"""
import torch
import torch.nn.functional as F
from scipy.stats import beta, binomtest, norm


class MLP(torch.nn.Module):
    def __init__(self, sizes=(784, 256, 256, 10)):
        super().__init__()
        self.layers = torch.nn.ModuleList(torch.nn.Linear(a, b) for a, b in zip(sizes[:-1], sizes[1:]))

    def forward(self, x):
        h = x.flatten(1)
        for i, layer in enumerate(self.layers):
            h = layer(h)
            if i < len(self.layers) - 1:
                h = F.relu(h)
        return h


def interval_linear(layer, lo, hi):
    """For y = W h + b with lo <= h <= hi: the centre mu = (hi + lo) / 2 and radius r = (hi - lo) / 2 give
    y_centre = W mu + b and y_radius = |W| r; return (y_centre - y_radius, y_centre + y_radius)."""
    # TODO 5.1: Bounds through a linear layer
    raise NotImplementedError("TODO 5.1")


def ibp_bounds(mlp, x, eps):
    """Start from the box [max(x - eps, 0), min(x + eps, 1)] (flattened), go through every linear layer with
    interval_linear and every ReLU (which is monotone: apply it to both bounds). Returns (lower, upper) of the
    logits."""
    # TODO 5.2: Bounds on the logits
    raise NotImplementedError("TODO 5.2")


def ibp_certified(mlp, x, y, eps):
    # TODO 5.3: Certified by intervals
    raise NotImplementedError("TODO 5.3")


def ibp_loss(mlp, x, y, eps, kappa=0.5):
    """The worst logits the bounds allow: the lower bound for the true class, the upper bound for every other.
    Loss = kappa * CE(logits of x, y) + (1 - kappa) * CE(worst logits, y)."""
    # TODO 5.4: Training with the bounds
    raise NotImplementedError("TODO 5.4")


def cp_lower(k, n, alpha):
    """The one-sided Clopper-Pearson lower bound at level 1 - alpha for k successes in n trials: the alpha
    quantile of Beta(k, n - k + 1); 0 when k = 0."""
    # TODO 5.5: The Clopper-Pearson bound
    raise NotImplementedError("TODO 5.5")


def smooth_counts(model, x, sigma, n, gen, batch=1000):
    """x: one image (1, 28, 28). Classify n copies x + sigma * N(0, I) (no clipping) in batches; return a LongTensor
    of the 10 class counts."""
    # TODO 5.6: Counting the classes of noisy copies
    raise NotImplementedError("TODO 5.6")


def smooth_predict(model, x, sigma, n, alpha, gen):
    """PREDICT of Cohen and colleagues: count n noisy copies; take the two most frequent classes with counts nA and
    nB; return the first if a two-sided binomial test of nA against nA + nB at p = 0.5 has p-value at most alpha,
    otherwise -1 (abstain)."""
    # TODO 5.7: The smoothed prediction
    raise NotImplementedError("TODO 5.7")


def smooth_certify(model, x, sigma, n0, n, alpha, gen):
    """CERTIFY of Cohen and colleagues: guess the class from n0 noisy copies; count n fresh copies; p_A = the
    Clopper-Pearson lower bound of the guessed class's count; if p_A < 0.5 abstain with (-1, 0.0); otherwise return
    (the class, sigma * Phi^-1(p_A))."""
    # TODO 5.8: Certification
    raise NotImplementedError("TODO 5.8")
