"""mlhelp.py: the helpers of the lab that make data whose truth is known. Everything else in the lab uses the food
data set; these are for the questions that need a known answer (Labs 2, 3, 5, 6, 13 and 15).

    f_true(x)                       the true curve: sin(2 pi x)
    curve(n, noise, seed)           n points (X of shape (n, 1), y): x uniform on [0, 1], y = f_true(x) + noise
    linear(n, w, noise, seed)       n points of a known linear model: X standard normal, y = 3 + X @ w + noise
    moons(n, noise, seed)           two interleaved half-moons in 2-D (X, y): scikit-learn's make_moons
    rings(n, noise, seed)           two concentric rings in 2-D (X, y): scikit-learn's make_circles (factor 0.5)
    cube(n, d, seed)                n points spread uniformly in the unit cube of d dimensions
    mixture_1d(n, seed)             n points of a known mixture of three Gaussians (MIX_W, MIX_MU, MIX_SD), with
                                    the component of each
    packing_line(n, seed)           a sequence from a hidden Markov model with a known truth: a packing machine
                                    that works normally or drifts (LINE_START, LINE_TRANS, LINE_EMIT)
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


def mixture_1d(n=600, seed=0):
    """n points of a known mixture of three Gaussians in one dimension (weights 0.5, 0.3, 0.2; means -2, 1, 4;
    standard deviations 0.8, 0.6, 1.0). Returns (x, z): the points and the component each came from (0, 1, 2)."""
    rng = np.random.default_rng(seed)
    w, mu, sd = MIX_W, MIX_MU, MIX_SD
    z = rng.choice(3, size=n, p=w)
    return rng.normal(mu[z], sd[z]), z


MIX_W = np.array([0.5, 0.3, 0.2])
MIX_MU = np.array([-2.0, 1.0, 4.0])
MIX_SD = np.array([0.8, 0.6, 1.0])

# The packing line: a machine fills packets of 200 g. It is either working normally (state 0) or drifting (state 1),
# and the weigher reports each packet as under weight (0), on weight (1) or over weight (2).
LINE_START = np.array([0.9, 0.1])
LINE_TRANS = np.array([[0.95, 0.05],
                       [0.10, 0.90]])
LINE_EMIT = np.array([[0.05, 0.90, 0.05],
                      [0.40, 0.30, 0.30]])


def packing_line(n=300, seed=0):
    """A sequence of n packets from the packing line, a hidden Markov model with a known truth (LINE_START,
    LINE_TRANS, LINE_EMIT). Returns (states, obs), two integer arrays of length n."""
    rng = np.random.default_rng(seed)
    s = np.empty(n, dtype=int)
    o = np.empty(n, dtype=int)
    s[0] = rng.choice(2, p=LINE_START)
    for t in range(n):
        if t:
            s[t] = rng.choice(2, p=LINE_TRANS[s[t - 1]])
        o[t] = rng.choice(3, p=LINE_EMIT[s[t]])
    return s, o
