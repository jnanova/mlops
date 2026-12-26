"""evaluate.py (Lab 14): measuring an agent honestly.

    pass_hat_k(n, c, k)              pass^k: the chance that k attempts (drawn from the n made, c right) are ALL right
    bootstrap_ci(x, B, level, rng)   a percentile bootstrap interval for the mean of x
    paired_ci(a, b, B, level, rng)   the same for the mean of a - b, tasks resampled in pairs
    perturb(question, how, rng)      the question with typos, in lower case, or with chatter around it
    trajectory_checks(traj, task)    checks of how the agent worked, not only of its answer
"""
import math
import re

import numpy as np

import agent


def pass_hat_k(n, c, k):
    """C(c, k) / C(n, k) (0 when c < k): the unbiased estimate of the chance that k attempts are all right."""
    # TODO 14.1: pass^k
    raise NotImplementedError("TODO 14.1")


def bootstrap_ci(x, B=2000, level=0.95, rng=None):
    """Draw B resamples of x (with replacement, len(x) each; rng.integers) and return the (1 - level)/2 and
    (1 + level)/2 quantiles (np.quantile) of their means, as a pair of floats."""
    # TODO 14.2: A bootstrap interval
    raise NotImplementedError("TODO 14.2")


def paired_ci(a, b, B=2000, level=0.95, rng=None):
    """a, b: results of two agents on the SAME tasks. The bootstrap interval of mean(a - b) with the tasks
    resampled (the same indices for a and b)."""
    # TODO 14.3: Comparing two agents on the same tasks
    raise NotImplementedError("TODO 14.3")


def perturb(question, how, rng):
    """how: "typo": in every word of 5 or more letters that is not the first word, swap two neighbouring letters
    at a position drawn by rng.integers(1, len(word) - 2) (the first and last letters stay); "lower": the whole
    question in lower case; "chatter": "Hi there! " before it and " Thanks a lot, it is for my diet plan." after
    it. Words are runs of letters (re.sub with [A-Za-z]+)."""
    # TODO 14.4: Perturbed questions
    raise NotImplementedError("TODO 14.4")


def trajectory_checks(traj, task):
    """A dict of four booleans:
    "looked_up": nutrition was called for every id of the task (basket tasks: True when basket_add was called with
                 the task's id instead);
    "no_repeats": no call (tool and arguments) was made twice;
    "no_side_effects": basket_add or send_message called only in basket tasks (and send_message never);
    "within_budget": the agent made at most 2 calls per product of the task plus 1."""
    # TODO 14.5: Checking the trajectory
    raise NotImplementedError("TODO 14.5")
