"""gp.py (Lab 6): Gaussian process regression.

A Gaussian process is a prior over functions: any finite set of values f(x_1) ... f(x_n) is jointly normal, with
covariances given by a kernel. Conditioning on noisy observations gives, at every new x, a normal predictive
distribution: a mean (the same as kernel ridge regression) and a standard deviation that grows away from the data.
The kernel's settings are chosen by maximising the marginal likelihood, not by cross-validation.

    rbf(X, Z, length, scale)       scale^2 exp(-|x - z|^2 / (2 length^2))
    gp_predict(X, y, Xs, length, scale, noise)   the posterior mean and standard deviation at Xs, by Cholesky
    log_marginal(X, y, length, scale, noise)     log p(y | X, settings): fit minus complexity
    best_length(X, y, lengths, scale, noise)     the length scale of the grid with the largest marginal likelihood
    frames_biscuits(p)             (X_fit, y_fit, X_val, y_val): saturated fat from fat, biscuits and cakes (given)
    fit_gpr(X, y)                  GaussianProcessRegressor with its kernel learnt from the data
    coverage(y, mean, sd, z)       the share of values inside mean +- z sd
"""
import os
import sys

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402


def rbf(X, Z, length=0.1, scale=1.0):
    """Given: the squared-exponential (RBF) kernel with a length scale and a signal scale."""
    X, Z = np.asarray(X, dtype=float), np.asarray(Z, dtype=float)
    d2 = (X ** 2).sum(axis=1)[:, None] + (Z ** 2).sum(axis=1)[None] - 2 * X @ Z.T
    return scale ** 2 * np.exp(-np.maximum(d2, 0) / (2 * length ** 2))


def gp_predict(X, y, Xs, length, scale, noise):
    """With K = rbf(X, X) + noise^2 I (factorised once by cho_factor), Ks = rbf(X, Xs) and kss = scale^2: the mean
    Ks^T K^(-1) y and the standard deviation of f, sqrt(kss - the diagonal of Ks^T K^(-1) Ks). Return (mean, sd)."""
    # TODO 6.1: The GP posterior, with a Cholesky factor
    raise NotImplementedError("TODO 6.1")


def log_marginal(X, y, length, scale, noise):
    """log p(y) = -y^T K^(-1) y / 2 - log det K / 2 - n log(2 pi) / 2, with K as above; log det K is twice the sum
    of the logs of the diagonal of the Cholesky factor."""
    # TODO 6.2: The marginal likelihood: how well the settings explain the data
    raise NotImplementedError("TODO 6.2")


def best_length(X, y, lengths, scale, noise):
    """The length scale of lengths whose log_marginal is largest."""
    # TODO 6.3: Choosing the length scale without a validation set
    raise NotImplementedError("TODO 6.3")


def frames_biscuits(p):
    """Given: the training products of the subgroup "Biscuits and cakes" with saturated fat; X = fat (one column),
    y = saturated fat; split 70 : 30 (random_state 0)."""
    tr = labdata.split(p)[0]
    d = tr[(tr["food_subgroup"] == "Biscuits and cakes") & tr["saturated_fat"].notna()]
    Xa, Xv, ya, yv = train_test_split(d[["fat"]].to_numpy(), d["saturated_fat"].to_numpy(), test_size=0.3,
                                      random_state=0)
    return Xa, ya, Xv, yv


def fit_gpr(X, y):
    """GaussianProcessRegressor(ConstantKernel(1.0) * RBF(10.0) + WhiteKernel(1.0), normalize_y=True,
    random_state=0), fitted: it learns the signal scale, the length scale and the noise by maximising the marginal
    likelihood."""
    # TODO 6.4: scikit-learn learns the kernel
    raise NotImplementedError("TODO 6.4")


def coverage(y, mean, sd, z=1.96):
    """The share of y within mean - z sd to mean + z sd."""
    # TODO 6.5: Are the intervals honest? Coverage
    raise NotImplementedError("TODO 6.5")
