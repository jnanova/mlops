"""backdoor.py (Lab 8): planting a backdoor through the training data, finding it, and federated learning.

A backdoor (Gu et al., 2017, "BadNets") is a behaviour that the attacker hides in a model through its training
data: the model is right on ordinary inputs, and gives the attacker's chosen label to any input that carries a
trigger. Here the trigger is a bright 3 x 3 square (every pixel at 1, the brightest value) near the bottom-right
corner of a photo, and the chosen label is 8, "Bag".
    add_trigger(x, size, value)            the photos with the trigger
    poison_set(x, y, rate, target, gen)    a training set in which a share `rate` of photos carry the trigger and
                                           the label `target`
    attack_success(model, x, y, target)    the share of photos of other classes that the trigger sends to target
    spectral_scores(F)                     how far each photo of one label lies along the top direction of their
                                           centred features (Tran et al., 2018)
    remove_top(scores, share)              drop the photos with the highest scores
    prune_dormant(model, x, share)         switch off the hidden units that clean photos use least (Liu et al., 2018)
    aggregate(updates, rule, trim, clip)   the server's step of federated learning: mean, coordinate-wise median,
                                           trimmed mean, or the mean of updates clipped to a norm
"""
import copy

import torch


def add_trigger(x, size=3, value=1.0):
    """x: photos (N, 1, 28, 28) in [0, 1]. Returns a copy in which the size x size square that ends one pixel from
    the bottom and right edges (rows and columns 27 - size to 26) is set to value."""
    # TODO 8.1: The trigger
    raise NotImplementedError("TODO 8.1")


def poison_set(x, y, rate, target, gen, size=3):
    """Chooses round(rate * N) photos whose label is not target (the first ones of torch.randperm(N, generator=gen)
    that qualify), adds the trigger to them and gives them the label target. Returns (x2, y2, the chosen indices
    sorted); x and y are not changed."""
    # TODO 8.2: A poisoned training set
    raise NotImplementedError("TODO 8.2")


def attack_success(model, x, y, target, size=3, batch=1000):
    """The attack success rate: among the photos whose label is not target, the share that the model labels target
    once the trigger is added."""
    # TODO 8.3: The attack success rate
    raise NotImplementedError("TODO 8.3")


def spectral_scores(F):
    """F: (n, d) features of the training photos that carry one label. Centre them; take the top right singular
    vector v of the centred matrix; the score of photo i is ((F_i - mean) . v)^2."""
    # TODO 8.4: Spectral signatures
    raise NotImplementedError("TODO 8.4")


def remove_top(scores, share):
    """A boolean mask that keeps every photo but the round(share * n) with the highest scores."""
    # TODO 8.5: Removing the outliers
    raise NotImplementedError("TODO 8.5")


def prune_dormant(model, x, share, batch=1000):
    """A copy of a sec.Net in which the round(share * hidden) units of the hidden layer (model.features) with the
    lowest mean activation on the clean photos x are switched off: their rows of weights and their biases in the
    last Linear layer of model.body, and their columns in model.head, set to 0. Returns (the copy, the indices of the
    pruned units, sorted)."""
    # TODO 8.6: Pruning dormant units
    raise NotImplementedError("TODO 8.6")


def aggregate(updates, rule="mean", trim=1, clip=None):
    """updates: (n, P), one flattened update (new weights minus the global weights) a client. Returns one update:
        "mean"     the mean of the n updates
        "median"   the median of each coordinate (torch.median: for an even n, the lower of the two middle values)
        "trimmed"  in each coordinate, drop the `trim` largest and `trim` smallest values and average the rest
        "clip"     scale each update with a norm above `clip` down to norm clip, then take the mean"""
    # TODO 8.7: Averaging the clients' updates
    raise NotImplementedError("TODO 8.7")
