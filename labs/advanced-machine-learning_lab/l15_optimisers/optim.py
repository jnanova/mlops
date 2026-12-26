"""optim.py (Lab 15): stochastic optimisation. Four rules for the next step, tried first on a narrow valley whose
answer is known, then on the network of Lab 13, and a last comparison: a network against boosted trees.

Every optimiser here keeps a state for each parameter and turns a gradient g into a step. The valley is
f(w) = (w_1^2 + 25 w_2^2) / 2: 25 times steeper across than along, like the loss of a model whose features are on
different scales. Its minimum is at (0, 0).

    valley(w), valley_grad(w)      the function and its gradient (given)
    SGD(lr)                        w -= lr g
    Momentum(lr, beta)             v = beta v + g; w -= lr v
    RMSProp(lr, rho, eps)          s = rho s + (1 - rho) g^2; w -= lr g / (sqrt(s) + eps)
    Adam(lr, b1, b2, eps)          m and s as above, corrected for their start at 0; w -= lr m_hat / (sqrt(s_hat) + eps)
    run(opt, w0, steps, grad)      the path of w over the steps (given)
    train(opt, X, y, ...)          the network of Lab 13 (given here) trained by mini-batches with an optimiser
    final_table(p)                 NOVA 4: a network (MLPClassifier) against HistGradientBoosting and LightGBM
"""
import os
import sys

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

SCALE = np.array([1.0, 25.0])


def valley(w):
    return 0.5 * float(np.sum(SCALE * np.asarray(w) ** 2))


def valley_grad(w):
    return SCALE * np.asarray(w, dtype=float)


class SGD:
    """Given, as the pattern: step(key, w, g) returns the new w for the parameter called key."""

    def __init__(self, lr=0.01):
        self.lr = lr

    def step(self, key, w, g):
        return w - self.lr * g


class Momentum:
    """v = beta v + g (v starts at 0, one v for each key); return w - lr v."""

    def __init__(self, lr=0.01, beta=0.9):
        self.lr, self.beta, self.v = lr, beta, {}

    def step(self, key, w, g):
        # TODO 15.1: Momentum: a velocity that remembers past gradients
        raise NotImplementedError("TODO 15.1")


class RMSProp:
    """s = rho s + (1 - rho) g^2 (s starts at 0); return w - lr g / (sqrt(s) + eps)."""

    def __init__(self, lr=0.01, rho=0.9, eps=1e-8):
        self.lr, self.rho, self.eps, self.s = lr, rho, eps, {}

    def step(self, key, w, g):
        # TODO 15.2: RMSProp: a step size for each coordinate
        raise NotImplementedError("TODO 15.2")


class Adam:
    """t counts the steps of each key (from 1). m = b1 m + (1 - b1) g; s = b2 s + (1 - b2) g^2;
    m_hat = m / (1 - b1^t); s_hat = s / (1 - b2^t); return w - lr m_hat / (sqrt(s_hat) + eps)."""

    def __init__(self, lr=0.001, b1=0.9, b2=0.999, eps=1e-8):
        self.lr, self.b1, self.b2, self.eps = lr, b1, b2, eps
        self.m, self.s, self.t = {}, {}, {}

    def step(self, key, w, g):
        # TODO 15.3: Adam: momentum and RMSProp together, with the start corrected
        raise NotImplementedError("TODO 15.3")


def run(opt, w0, steps, grad=valley_grad):
    """Given: the path, an array (steps + 1) x 2, of opt from w0."""
    w = np.asarray(w0, dtype=float)
    path = [w.copy()]
    for _ in range(steps):
        w = opt.step("w", w, grad(w))
        path.append(w.copy())
    return np.array(path)


def steps_to_reach(opt, w0=(-8.0, 1.0), tol=1e-3, max_steps=5000):
    """The number of steps of opt on the valley from w0 until the distance to (0, 0) is below tol, and stays
    below it for 50 more steps; max_steps if that never happens."""
    # TODO 15.4: How many steps to the bottom?
    raise NotImplementedError("TODO 15.4")


def _forward(P, X):
    z1 = X @ P["W1"] + P["b1"]
    a1 = np.maximum(z1, 0)
    return 1 / (1 + np.exp(-(a1 @ P["W2"] + P["b2"]).ravel())), z1, a1


def _grads(P, X, y):
    p, z1, a1 = _forward(P, X)
    dz2 = ((p - y) / len(y))[:, None]
    dz1 = (dz2 @ P["W2"].T) * (z1 > 0)
    return {"W1": X.T @ dz1, "b1": dz1.sum(axis=0), "W2": a1.T @ dz2, "b2": dz2.sum(axis=0)}


def _loss(P, X, y):
    p = np.clip(_forward(P, X)[0], 1e-12, 1 - 1e-12)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def train(opt, X, y, hidden=32, epochs=30, batch=32, seed=0):
    """Given the network of Lab 13 (He initialisation, the same forward and backward): mini-batches of batch rows,
    each parameter updated with opt.step(name, P[name], grad). Returns the loss on (X, y) after every epoch."""
    X, y = np.asarray(X, dtype=float), np.asarray(y, dtype=float)
    rng = np.random.default_rng(seed)
    d = X.shape[1]
    P = {"W1": rng.normal(0, np.sqrt(2 / d), (d, hidden)), "b1": np.zeros(hidden),
         "W2": rng.normal(0, np.sqrt(2 / hidden), (hidden, 1)), "b2": np.zeros(1)}
    order = np.random.default_rng(seed + 1)
    hist = []
    for _ in range(epochs):
        o = order.permutation(len(y))
        for s in range(0, len(y), batch):
            b = o[s:s + batch]
            g = _grads(P, X[b], y[b])
            for k in P:
                P[k] = opt.step(k, P[k], g[k])
        hist.append(_loss(P, X, y))
    return hist


def frames_nova(p):
    """Given: the products of Lab 13 (NOVA 4 from the seven nutrients), as raw values (not yet transformed)."""
    d = labdata.complete(labdata.split(p)[0], labdata.NUTRIENTS)
    d = d[d["nova_group"].notna()]
    y = (d["nova_group"] == 4).astype(int).to_numpy()
    Xa, Xv, ya, yv = train_test_split(d[labdata.NUTRIENTS].to_numpy(), y, test_size=0.25, random_state=0, stratify=y)
    return Xa, ya, Xv, yv


def final_table(Xa, ya, Xv, yv):
    """A DataFrame, index the four models, columns "accuracy" and "AUC" on the validation part:
      "logistic regression":  make_pipeline(FunctionTransformer(np.log1p), StandardScaler(), LogisticRegression())
      "neural network":       make_pipeline(FunctionTransformer(np.log1p), StandardScaler(),
                              MLPClassifier((64, 32), alpha=1e-3, max_iter=500, early_stopping=True, random_state=0))
      "HistGradientBoosting": HistGradientBoostingClassifier(random_state=0) on the raw values
      "LightGBM":             lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, verbose=-1, random_state=0)"""
    # TODO 15.5: A network against boosted trees, on a table
    raise NotImplementedError("TODO 15.5")
