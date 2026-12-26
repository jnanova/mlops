"""mlhelp.py: the three helpers of the lab that make data whose truth is known. Everything else in the lab uses the
food data set; these are for the few questions that need a known answer (Labs 1, 2, 7, 9, 14, 15).

    f_true(x)                       the true curve: sin(2 pi x)
    curve(n, noise, seed)           n points (X of shape (n, 1), y): x uniform on [0, 1], y = f_true(x) + noise
    linear(n, w, noise, seed)       n points of a known linear model: X standard normal, y = 3 + X @ w + noise
    moons(n, noise, seed)           two interleaved half-moons in 2-D (X, y): scikit-learn's make_moons
    rings(n, noise, seed)           two concentric rings in 2-D (X, y): scikit-learn's make_circles (factor 0.5)
    cube(n, d, seed)                n points spread uniformly in the unit cube of d dimensions
"""
import numpy as np


def f_true(x):
    return np.sin(2 * np.pi * np.asarray(x, dtype=float))


def curve(n=30, noise=0.3, seed=0):
    rng = np.random.default_rng(seed)
    x = np.sort(rng.uniform(0, 1, n))
    return x.reshape(-1, 1), f_true(x) + rng.normal(0, noise, n)


def linear(n=200, w=(2.0, -1.0, 0.5), noise=1.0, seed=0):
    rng = np.random.default_rng(seed)
    w = np.asarray(w, dtype=float)
    X = rng.normal(size=(n, len(w)))
    return X, 3.0 + X @ w + rng.normal(0, noise, n)


def moons(n=400, noise=0.08, seed=0):
    from sklearn.datasets import make_moons
    return make_moons(n_samples=n, noise=noise, random_state=seed)


def rings(n=400, noise=0.06, seed=0):
    from sklearn.datasets import make_circles
    return make_circles(n_samples=n, noise=noise, factor=0.5, random_state=seed)


def cube(n=500, d=2, seed=0):
    return np.random.default_rng(seed).random((n, d))
