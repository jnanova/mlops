"""attacks.py (Lab 2): white-box evasion attacks on an image classifier.

The attacker knows the network and its weights, and may change each pixel of an image x (values in [0, 1]) so that
the change delta stays within a budget: ||delta||_inf <= eps (no pixel moves by more than eps) or ||delta||_2 <= eps.
An untargeted attack wants any wrong class; a targeted attack wants one chosen class t.

    fgsm(model, x, y, eps)                           one step of size eps along the sign of the gradient
                                                     (Goodfellow and colleagues, 2015)
    project(x_adv, x, eps, norm)                     the nearest point within the budget, then pixels in [0, 1]
    margin_loss(logits, y, target=None)              the loss of Carlini and Wagner (2017): how far the true class
                                                     (or the target) is from winning
    pgd(model, x, y, eps, alpha, steps, ...)         projected gradient descent (Madry and colleagues, 2018)
    robust_accuracy(model, x, y, attack)             the share of images still classified correctly after attack
    smallest_eps(model, x, y, attack, hi, iters)     for each image, the smallest budget at which the attack
                                                     succeeds, by bisection
"""
import torch
import torch.nn.functional as F


def _b(v, x):
    """A budget or step size for every image: a number, or a tensor with one value per image, shaped to broadcast
    against the images x."""
    if torch.is_tensor(v):
        return v.view(-1, *([1] * (x.dim() - 1)))
    return v


def fgsm(model, x, y, eps):
    """x: (B, 1, 28, 28) in [0, 1]; y: (B,) true labels. x + eps * sign(grad of the cross-entropy), in [0, 1]."""
    # TODO 2.1: The fast gradient sign method
    raise NotImplementedError("TODO 2.1")


def project(x_adv, x, eps, norm="linf"):
    """Move x_adv to the nearest point x + delta with ||delta|| <= eps ("linf": clip each pixel's change to
    [-eps, eps]; "l2": scale each image's change down to length eps if it is longer), then clip pixels to [0, 1].
    eps is a number or a tensor of one budget per image (use _b(eps, x) to shape it)."""
    # TODO 2.2: Projection onto the budget
    raise NotImplementedError("TODO 2.2")


def margin_loss(logits, y, target=None):
    """Untargeted: max over j != y of z_j, minus z_y (positive exactly when the image is misclassified). Targeted:
    z_t minus max over j != t of z_j (positive exactly when the target wins). One number per image."""
    # TODO 2.3: The margin loss
    raise NotImplementedError("TODO 2.3")


def pgd(model, x, y, eps, alpha, steps, norm="linf", loss="ce", target=None, random_start=True, gen=None):
    """Projected gradient ascent on the attacker's loss: from x (or from a random point of the budget), repeat
    steps times: move by alpha along the steepest direction of the norm (the sign of the gradient for "linf"; the
    gradient divided by its L2 length for "l2"), then project. loss "ce": the cross-entropy of y (untargeted) or
    minus the cross-entropy of the target; "margin": margin_loss. Untargeted attacks keep, for each image, the first
    point found that is misclassified; targeted ones the first that is classified as the target. The random start is
    uniform in the L-infinity box, or a random direction of length eps times U(0, 1) for L2, drawn from gen."""
    # TODO 2.4: Projected gradient descent
    raise NotImplementedError("TODO 2.4")


def robust_accuracy(model, x, y, attack, batch=500):
    """attack(model, xb, yb) -> adversarial images. The share of all images that the model classifies correctly
    after the attack (an image already misclassified counts as an error, whatever the attack does)."""
    # TODO 2.5: Robust accuracy
    raise NotImplementedError("TODO 2.5")


def smallest_eps(model, x, y, attack, hi=0.5, iters=8):
    """attack(model, x, y, eps) -> adversarial images, where eps is a tensor of one budget per image. For each image
    that is classified correctly, the smallest budget in (0, hi] at which the attack succeeds, found by bisection
    on [0, hi] (iters halvings; the upper end of the last interval is returned); float("inf") if the attack fails
    even at hi; 0.0 for images already misclassified."""
    # TODO 2.6: The smallest successful budget
    raise NotImplementedError("TODO 2.6")
