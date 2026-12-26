"""robust.py (Lab 4): training for robustness, and evaluating a defence honestly.

    pgd_train_epoch(model, opt, x, y, eps, alpha, steps, batch, gen)
                                        one epoch of adversarial training (Madry and colleagues, 2018): every batch
                                        is replaced by its PGD adversarial examples before the update
    trades_loss(model, x, y, eps, alpha, steps, beta, gen)
                                        the TRADES loss (Zhang and colleagues, 2019): cross-entropy on the clean
                                        images plus beta times the KL divergence between the predictions on the
                                        clean and on the adversarial images, the adversary maximising that divergence
    Quantise(model, levels)             a "defence": round every pixel to one of `levels` grey levels, then classify
                                        (bit-depth reduction, Xu and colleagues, 2018)
    bpda_quantise(x, levels)            the same rounding, with the gradient of the identity on the way back
                                        (Backward Pass Differentiable Approximation, Athalye and colleagues, 2018)
    sanity(results)                     the warnings of an evaluation (Carlini and colleagues, 2019)
"""
import torch
import torch.nn.functional as F

import advlib


def pgd_train_epoch(model, opt, x, y, eps, alpha, steps, batch=128, gen=None):
    """For each batch, in an order drawn from gen: make PGD adversarial examples (cross-entropy, L-infinity, random
    start) with the model in evaluation mode, then take one optimiser step on their cross-entropy in training mode.
    Returns the mean loss over the epoch."""
    # TODO 4.1: One epoch of adversarial training
    raise NotImplementedError("TODO 4.1")


def trades_loss(model, x, y, eps, alpha, steps, beta=6.0, gen=None):
    """The inner maximisation starts at x plus small noise (0.001 times N(0, 1)) and takes `steps` sign steps of size
    alpha on KL(p(x) || p(x')) with p(x) held fixed, projected to the L-infinity ball of radius eps and to [0, 1].
    The loss is the mean cross-entropy at x plus beta times the mean (over the batch) KL(p(x) || p(x')). The KL of
    a batch is sum p log(p / q) over the classes, from log-softmaxes (F.kl_div(log_q, log_p, log_target=True))."""
    # TODO 4.2: The TRADES loss
    raise NotImplementedError("TODO 4.2")


class Quantise(torch.nn.Module):
    """Pixels rounded to `levels` grey levels (round(x * (levels - 1)) / (levels - 1)), then the model. The rounding
    has gradient zero almost everywhere: a gradient attack through it sees nothing."""

    def __init__(self, model, levels=4, bpda=False):
        super().__init__()
        self.model, self.levels, self.bpda = model, levels, bpda

    def forward(self, x):
        # TODO 4.3: The quantising defence
        raise NotImplementedError("TODO 4.3")


def bpda_quantise(x, levels):
    """The value of the rounding on the way forward, the gradient of the identity on the way back: write it as
    x + (rounded - x) with the bracket detached from the graph."""
    # TODO 4.4: BPDA: a straight-through rounding
    raise NotImplementedError("TODO 4.4")


def sanity(r):
    """r: the results of an evaluation of one model, a dict with
        "clean"          accuracy with no attack
        "pgd"            {steps: robust accuracy} of white-box PGD at the budget being claimed, for 2 or more numbers
                         of steps
        "noise"          accuracy under uniform random noise of the same budget
        "transfer"       robust accuracy under a transfer attack from a surrogate at the same budget
        "large_eps"      robust accuracy of PGD at a very large budget (0.5 in L-infinity)
    Returns the list of warnings, in this order:
        "more PGD steps lower the accuracy by more than 2 points: the attack has not converged"
        "random noise lowers the accuracy more than PGD: the gradients mislead the attack"
        "a transfer attack does better than the white-box attack: the gradients are masked"
        "accuracy at a very large budget is above 10%: the attack is not working"
    each when it applies; "more steps" compares the fewest and the most steps."""
    # TODO 4.5: The sanity checks
    raise NotImplementedError("TODO 4.5")
