"""mlp.py (Lab 13): a neural network with one hidden layer, written in NumPy, from the forward pass to training.

    x (d) --W1, b1--> z1 --ReLU--> a1 (hidden units) --W2, b2--> z2 --sigmoid--> p = P(y = 1 | x)

The loss is the mean cross-entropy of Machine Learning (log loss). Backpropagation is the chain rule applied from the loss
back to every weight, reusing what the forward pass computed. A gradient check compares it with finite differences.

    init(d, hidden, seed)          W1 (d x hidden), b1, W2 (hidden x 1), b2: He initialisation, biases 0
    forward(P, X)                  (p, cache): the probabilities and what backward needs
    loss(p, y)                     mean cross-entropy, with p clipped to [1e-12, 1 - 1e-12]
    backward(P, cache, y)          the gradients of the loss with respect to W1, b1, W2, b2
    grad_check(P, X, y, eps)       the largest relative difference between backward and finite differences
    train(X, y, hidden, lr, epochs, batch, seed)   mini-batch gradient descent: (P, history of the loss)
    predict(P, X)                  1 where p >= 0.5
    frames_nova(p)                 (X_fit, y_fit, X_val, y_val): NOVA 4 from log(1 + nutrients), standardised (given)
"""
import os
import sys

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402


def init(d, hidden, seed=0):
    """rng = np.random.default_rng(seed); W1 = rng.normal(0, sqrt(2 / d), (d, hidden)), then
    W2 = rng.normal(0, sqrt(2 / hidden), (hidden, 1)); b1 = zeros(hidden), b2 = zeros(1). A dict with these four."""
    # TODO 13.1: Initial weights: random, and of the right size
    raise NotImplementedError("TODO 13.1")


def forward(P, X):
    """z1 = X W1 + b1; a1 = max(z1, 0); z2 = a1 W2 + b2 (one column); p = 1 / (1 + exp(-z2)), as a flat array.
    Return (p, cache), cache a dict with X, z1, a1 and p."""
    # TODO 13.2: The forward pass
    raise NotImplementedError("TODO 13.2")


def loss(p, y):
    """- mean of y log p + (1 - y) log(1 - p)."""
    # TODO 13.3: The loss
    raise NotImplementedError("TODO 13.3")


def backward(P, cache, y):
    """With n rows: dz2 = (p - y) / n (a column); dW2 = a1^T dz2; db2 = sum of dz2; da1 = dz2 W2^T;
    dz1 = da1 where z1 > 0, else 0; dW1 = X^T dz1; db1 = column sums of dz1. A dict with keys W1, b1, W2, b2."""
    # TODO 13.4: Backpropagation: the chain rule, from the loss back
    raise NotImplementedError("TODO 13.4")


def grad_check(P, X, y, eps=1e-6):
    """For every entry of every parameter: the central difference (loss(w + eps) - loss(w - eps)) / (2 eps),
    against backward. Return the largest |a - b| / max(1e-8, |a| + |b|) over all entries."""
    # TODO 13.5: The gradient check
    raise NotImplementedError("TODO 13.5")


def train(X, y, hidden=16, lr=0.5, epochs=200, batch=32, seed=0):
    """P = init(d, hidden, seed); rng = np.random.default_rng(seed + 1). Each epoch: shuffle the rows
    (rng.permutation), and for each batch of up to batch rows, forward, backward and P[k] -= lr * grad[k]. After
    each epoch, record the loss on all of (X, y). Return (P, history)."""
    # TODO 13.6: Training: mini-batch gradient descent
    raise NotImplementedError("TODO 13.6")


def predict(P, X):
    """1 where the probability is at least 0.5, else 0."""
    return (forward(P, X)[0] >= 0.5).astype(int)


def frames_nova(p):
    """Given: the products of Advanced Machine Learning Lab 1 (NOVA group and the seven nutrients), as log(1 + x), standardised with
    the scaler of the part to fit."""
    d = labdata.complete(labdata.split(p)[0], labdata.NUTRIENTS)
    d = d[d["nova_group"].notna()]
    y = (d["nova_group"] == 4).astype(int).to_numpy()
    Xa, Xv, ya, yv = train_test_split(np.log1p(d[labdata.NUTRIENTS].to_numpy()), y, test_size=0.25, random_state=0,
                                      stratify=y)
    s = StandardScaler().fit(Xa)
    return s.transform(Xa), ya, s.transform(Xv), yv
