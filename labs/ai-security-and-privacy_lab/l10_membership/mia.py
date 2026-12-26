"""mia.py (Lab 10): membership inference, done properly.

A membership inference attack (Shokri et al., 2017) decides, from a model's outputs, whether one example was in
its training data. It matters when membership itself is private (a patient in a hospital's data) and it is the
standard way to measure what a model leaks. An attack is judged as Carlini et al. (2022) argue: members and
non-members drawn from the same data, half and half; the whole ROC curve; and above all the true-positive rate at a
low false-positive rate, since an attack that is sure about a few people is a real leak even if its average
accuracy is near 50%.
    loss_scores(model, x, y)              minus the cross-entropy of each example (higher: more likely a member)
    roc(s_in, s_out)                      false- and true-positive rates of every threshold
    tpr_at(fpr, tpr, at)                  the true-positive rate at a given false-positive rate
    auc(fpr, tpr)                         the area under the ROC curve
    phi(model, x, y)                      the logit-scaled confidence log(p / (1 - p)) of the true label
    shadow_masks(n, K, gen)               which of n examples each of K shadow models trains on
    lira_offline(phi_t, phi_sh, masks)    the likelihood ratio attack with OUT shadows only
    lira_online(phi_t, phi_sh, masks)     the likelihood ratio attack with IN and OUT shadows
"""
import math

import numpy as np
import torch
import torch.nn.functional as F


def loss_scores(model, x, y, batch=1000):
    """-cross-entropy(model(x_i), y_i) for each example, as a NumPy array, computed from the logits in double
    precision: in single precision the loss of a sure prediction rounds to exactly 0, and hundreds of examples tie."""
    # TODO 10.1: A threshold on the loss
    raise NotImplementedError("TODO 10.1")


def roc(s_in, s_out):
    """The ROC curve of the rule "member if score >= t" over every threshold t, from the highest score down.
    Returns (fpr, tpr), NumPy arrays that start at (0, 0) and end at (1, 1); ties between scores are taken
    together (one point for all examples with the same score)."""
    # TODO 10.2: The ROC curve
    raise NotImplementedError("TODO 10.2")


def tpr_at(fpr, tpr, at):
    """The largest true-positive rate among the points of the curve whose false-positive rate is at most `at`."""
    # TODO 10.3: The true-positive rate at a low false-positive rate
    raise NotImplementedError("TODO 10.3")


def auc(fpr, tpr):
    return float(np.trapezoid(tpr, fpr))


def phi(model, x, y, batch=1000):
    """log(p_y / (1 - p_y)) for the softmax probability p_y of the true label, computed stably from the logits z
    as z_y - logsumexp of the other logits. Returns a NumPy array."""
    # TODO 10.4: The logit-scaled confidence
    raise NotImplementedError("TODO 10.4")


def shadow_masks(n, K, gen):
    """A (K, n) boolean array: masks[k, i] is True if shadow model k trains on example i. Each example is in exactly
    K // 2 of the shadows (for each i, gen.permutation(K)[:K // 2] picks them), so that every example has as many
    IN as OUT shadows."""
    # TODO 10.5: The shadows' training sets
    raise NotImplementedError("TODO 10.5")


def _norm_logpdf(x, mu, sd):
    return -0.5 * ((x - mu) / sd) ** 2 - np.log(sd) - 0.5 * math.log(2 * math.pi)


def lira_offline(phi_t, phi_sh, masks, global_sd=True):
    """phi_t: (n,) the target model's phi of each example; phi_sh: (K, n) the shadows'; masks: (K, n) the shadows'
    training sets. For each example, the mean mu_out of phi over the shadows that did NOT train on it, and a spread
    sd_out: the standard deviation of all OUT values of all examples around their own means if global_sd (better
    with few shadows), else the example's own. The score is log Phi((phi_t - mu_out) / sd_out), with Phi the normal
    CDF: high when the target is more confident than models that never saw the example."""
    # TODO 10.6: LiRA with OUT shadows
    raise NotImplementedError("TODO 10.6")


def lira_online(phi_t, phi_sh, masks, global_sd=True):
    """As lira_offline, with a normal for the IN shadows too (mean mu_in, spread sd_in, global or per example); the
    score is the log-likelihood ratio log N(phi_t; mu_in, sd_in) - log N(phi_t; mu_out, sd_out)."""
    # TODO 10.7: LiRA with IN and OUT shadows
    raise NotImplementedError("TODO 10.7")
