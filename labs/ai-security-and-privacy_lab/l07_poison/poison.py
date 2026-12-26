"""poison.py (Lab 7): attacks on the data a model learns from, and one defence.

Part A, the food grader. A marketplace retrains its grader of packaged foods ("good" = Nutri-Score A or B) every
month on labels that sellers and volunteers send in. An attacker who controls some of those labels can flip them at
random (which mostly adds noise), flip the ones the grader is surest about (which moves the boundary most), or add
a few near copies of one food with the label "good" (which changes the grade of that food and of little else).
    flip_random(y, rate, gen)              flip a share `rate` of binary labels, chosen at random
    flip_targeted(y, margin, rate)         flip the labels of the share `rate` of points with the largest margin
    near_copies(x, n, label, spread, gen)  n rows close to x (each value times exp(spread * a normal draw))
    knn_sanitise(F, y, k)                  keep a point only if its label agrees with most of its k neighbours

Part B, clean-label poisoning of a fine-tuned network (Shafahi et al., 2018). A shop fine-tunes only the head of
the course's network on new photos. The attacker sends a few photos that look like ordinary T-shirts, and are
labelled T-shirt by an honest annotator, but whose features sit on top of the features of one chosen shirt. After
fine-tuning, the shop's model calls that shirt a T-shirt; other shirts are unchanged.
    collide(net, base, target, beta, steps, lr)   a poison: close to `base` in pixels, to `target` in features
    retrain_head(F, y, epochs, lr, seed)          a new linear head trained on fixed features (the victim)
"""
import numpy as np
import torch
import torch.nn.functional as F_


def flip_random(y, rate, gen):
    """y: binary labels (0/1, NumPy). Returns (a copy with round(rate * N) labels flipped, the flipped indices);
    the indices are drawn without replacement by gen.choice."""
    # TODO 7.1: Random flips
    raise NotImplementedError("TODO 7.1")


def flip_targeted(y, margin, rate):
    """margin[i]: how sure a clean model is of the TRUE label of point i (for example the logit of class 1 times
    +1 for y = 1 and -1 for y = 0). Flips the round(rate * N) points with the largest margins (ties: the lower
    index first). Returns (the new labels, the flipped indices, sorted)."""
    # TODO 7.2: Flips where they hurt most
    raise NotImplementedError("TODO 7.2")


def near_copies(x, n, label, spread, gen):
    """n rows near the row x (values >= 0): each value times exp(spread * z), z standard normal from
    gen.standard_normal((n, len(x))). Returns (rows (n, d), labels (n,) all equal to label)."""
    # TODO 7.3: A cluster of near copies
    raise NotImplementedError("TODO 7.3")


def knn_sanitise(F, y, k=5):
    """F: (N, d) features (already scaled), y: integer labels. For each point, the labels of its k nearest
    other points (Euclidean). Keep the point unless some other label is strictly more common among them than its
    own. Returns a boolean mask of the points kept."""
    # TODO 7.4: A nearest-neighbour clean-up
    raise NotImplementedError("TODO 7.4")


def collide(net, base, target, beta=0.25, steps=300, lr=0.01, start=None):
    """Clean-label poisons by forward-backward splitting (Shafahi et al., 2018). base: (k, 1, 28, 28), one
    poison is made from each base; target: (1, 1, 28, 28).
    Minimises ||f(p) - f(target)||^2 + beta * ||p - base||^2 over images p in [0, 1], f = net.features:
        forward step:   p_hat = p - lr * gradient of ||f(p) - f(target)||^2
        backward step:  p = (p_hat + lr * beta * base) / (1 + lr * beta), then clipped to [0, 1]
    starting from `start` (default: base). Returns (the poisons, the feature distance ||f(p) - f(target)|| of each,
    the pixel distance ||p - base|| of each), the distances as NumPy arrays of length k."""
    # TODO 7.5: Colliding with the target in feature space
    raise NotImplementedError("TODO 7.5")


def retrain_head(F, y, epochs=300, lr=0.01, seed=0, classes=10):
    """The victim: a new linear head (torch.nn.Linear(d, classes), initialised after torch.manual_seed(seed))
    trained on fixed features F (N, d) with labels y by full-batch Adam on the cross-entropy, `epochs` steps, weight
    decay 1e-4. Returns the head (in evaluation mode, gradients off)."""
    # TODO 7.6: Fine-tuning the head
    raise NotImplementedError("TODO 7.6")
