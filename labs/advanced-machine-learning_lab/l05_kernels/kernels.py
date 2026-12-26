"""kernels.py (Lab 5): kernel methods.

A kernel k(x, z) is an inner product of feature vectors phi(x) . phi(z) that can be computed without ever making
phi. Any method that uses the data only through inner products can then work in that feature space: ridge
regression becomes kernel ridge regression, and PCA becomes kernel PCA. The price is an n x n matrix.

    rbf_gram(X, Z, gamma)          the matrix of exp(-gamma |x - z|^2) for every row x of X and z of Z
    phi2(X)                        the explicit features of the kernel (x . z + 1)^2 in two dimensions
    krr_fit(K, y, lam)             the dual weights a = (K + lam I)^(-1) y of kernel ridge regression
    krr_predict(K_new, a)          predictions K(new, train) a
    frames_satfat(p)               (X_fit, y_fit, X_val, y_val): saturated fat from six nutrients, standardised (given)
    satfat_models(Xa, ya, Xv, yv)  validation R squared and fitting time of ridge, kernel ridge and Nystroem + ridge
    kpca_rings(X, gamma)           the coordinates of PCA (two) and of RBF kernel PCA (three) for the two rings
"""
import os
import sys
import time

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA, KernelPCA
from sklearn.kernel_approximation import Nystroem
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

SATFAT_FEATURES = ["fat", "carbohydrates", "sugars", "protein", "salt", "energy_kcal"]


def rbf_gram(X, Z, gamma):
    """G[i, j] = exp(-gamma |X_i - Z_j|^2), using |x - z|^2 = |x|^2 + |z|^2 - 2 x . z (clip tiny negatives to 0)."""
    # TODO 5.1: The Gram matrix of the RBF kernel
    raise NotImplementedError("TODO 5.1")


def phi2(X):
    """For rows (x1, x2): the six features (1, sqrt2 x1, sqrt2 x2, x1^2, x2^2, sqrt2 x1 x2), whose inner products are
    (x . z + 1)^2."""
    # TODO 5.2: The kernel trick, checked: an explicit feature map
    raise NotImplementedError("TODO 5.2")


def krr_fit(K, y, lam):
    """a = (K + lam I)^(-1) y, by np.linalg.solve (never by inverting)."""
    # TODO 5.3: Kernel ridge regression: one linear system
    raise NotImplementedError("TODO 5.3")


def krr_predict(K_new, a):
    """f(x) = sum over training points i of a_i k(x, x_i): the matrix K_new (new x train) times a."""
    # TODO 5.4: Predictions: a weighted sum of kernels centred on the training points
    raise NotImplementedError("TODO 5.4")


def frames_satfat(p, n_fit=3000):
    """Given: the training products with saturated fat and SATFAT_FEATURES all given, split 75 : 25 (random_state
    0); the part to fit is cut to its first n_fit rows. Standardised with the scaler of the part to fit."""
    d = labdata.complete(labdata.split(p)[0], SATFAT_FEATURES + ["saturated_fat"])
    Xa, Xv, ya, yv = train_test_split(d[SATFAT_FEATURES].to_numpy(), d["saturated_fat"].to_numpy(),
                                      test_size=0.25, random_state=0)
    Xa, ya = Xa[:n_fit], ya[:n_fit]
    sc = StandardScaler().fit(Xa)
    return sc.transform(Xa), ya, sc.transform(Xv), yv


def satfat_models(Xa, ya, Xv, yv):
    """A DataFrame, index "Ridge", "KernelRidge", "Nystroem + Ridge", columns "R2" (on the validation part) and
    "seconds" (to fit): Ridge(alpha=1.0); KernelRidge(alpha=0.1, kernel="rbf", gamma=0.2);
    make_pipeline(Nystroem(gamma=0.2, n_components=300, random_state=0), Ridge(alpha=0.1)). Time with
    time.perf_counter."""
    # TODO 5.5: A kernel on the data: what it gains, and what it costs
    raise NotImplementedError("TODO 5.5")


def kpca_rings(X, gamma=1.0):
    """(Z_pca, Z_kpca): the coordinates of PCA(2) and of KernelPCA(3, kernel="rbf", gamma=gamma), fitted to X."""
    # TODO 5.6: Kernel PCA: directions that are curved in the plane
    raise NotImplementedError("TODO 5.6")
