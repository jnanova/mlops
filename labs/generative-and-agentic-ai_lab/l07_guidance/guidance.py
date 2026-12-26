"""guidance.py (Lab 7): steering the course's class-conditional flow model.

Classifier-free guidance (Ho and Salimans, 2022): one network gives the conditional velocity v(x, t, y) and, with
the class replaced by "no class" (10), the unconditional one v(x, t); sampling uses
    v_w = v(x, t) + w (v(x, t, y) - v(x, t)),
so w = 1 is the plain conditional model, w = 0 the unconditional one, and w > 1 pushes further towards what makes
the class y different. Guidance by a classifier works through the clean-image prediction x0_hat: move it up the
gradient of log p(y | x0_hat) and rebuild the step around it.

    cfg_velocity(net, x, t, y, w)           the guided velocity, from ONE batched call of the network
    sample(net, y, w, steps, gen, neg=None) Euler sampling with guidance; neg: a class to steer away from
    class_accuracy(images, y, clf)          the share of images that the classifier assigns to their class
    diversity(feats, y)                     the mean distance between pairs of images of the same class
    classifier_step(net, clf, x, t, tn, y, lam)   one step with guidance by the classifier
"""
import torch
import torch.nn.functional as F

NONE = 10


def cfg_velocity(net, x, t, y, w, neg=None):
    """x: (B, 1, 28, 28); t a number; y: (B,) classes. Evaluate the network once on the batch doubled: the first
    half with y, the second with `neg` (a (B,) tensor of classes to steer away from) or, if neg is None, with
    "no class". Returns v_other + w (v_y - v_other)."""
    # TODO 7.1: The guided velocity
    raise NotImplementedError("TODO 7.1")


def sample(net, y, w, steps=16, gen=None, neg=None):
    """Noise from gen, then Euler steps from t = 1 to 0 on a uniform grid with cfg_velocity. Returns x (B, 1, 28, 28)."""
    # TODO 7.2: Sampling with guidance
    raise NotImplementedError("TODO 7.2")


def class_accuracy(images, y, clf):
    """images: uint8 (B, 28, 28); y: (B,) classes. The share whose most likely class under clf is y."""
    # TODO 7.3: Faithfulness to the class
    raise NotImplementedError("TODO 7.3")


def diversity(feats, y):
    """feats: (B, k) NumPy features; y: (B,) classes. For each class with at least two images, the mean Euclidean
    distance between all pairs of its images; returns the average over those classes."""
    # TODO 7.4: Diversity within a class
    raise NotImplementedError("TODO 7.4")


def classifier_step(net, clf, x, t, tn, y, lam):
    """One step from t to tn < t with guidance by the classifier: v = net(x, t, no class); x0 = x - t v and
    eps = x + (1 - t) v; g = the gradient of sum log softmax(clf(x0))[y] with respect to x0; x0' = x0 + lam g; then
    eps' = (x - (1 - t) x0') / t and the step lands at (1 - tn) x0' + tn eps'. Returns the new x (no gradient)."""
    # TODO 7.5: Guidance by a classifier
    raise NotImplementedError("TODO 7.5")
