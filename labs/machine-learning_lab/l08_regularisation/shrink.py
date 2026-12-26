"""shrink.py (Lab 8): ridge, lasso and elastic net; regularised logistic regression.

The case: saturated fat from six numbers on the label (fat, carbohydrates, sugars, protein, salt, energy), with all
products of these and their squares and cubes as features: 83 features. With only 200 products to learn from,
least squares fits the noise and fails badly on new products; a penalty on the size of the weights rescues it.

    FEATURES                           the six numbers
    frames(p, n_small)                 (small, valid): n_small training products to fit, the other training
                                       products to validate (given)
    ridge_closed_form(X, y, lam)       (b, w): ridge regression from its formula, intercept not penalised
    ridge_path(Z, y, alphas)           the ridge coefficients for each alpha (one row per alpha)
    soft_threshold(z, t)               sign(z) max(|z| - t, 0)
    lasso_counts(Z, y, alphas)         the number of non-zero lasso coefficients for each alpha
    compare_small(small, valid, degree)   validation RMSE of least squares, ridge and lasso (penalties by CV)
    elastic_counts(Z, y, alpha, ratios)   non-zero coefficients of the elastic net for each l1_ratio
    logistic_l1_counts(X, y, Cs)       non-zero coefficients of L1-penalised logistic regression for each C
"""
import os
import sys
import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import ElasticNet, Lasso, LassoCV, LinearRegression, LogisticRegression, Ridge, RidgeCV
from sklearn.metrics import root_mean_squared_error
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["fat", "carbohydrates", "sugars", "protein", "salt", "energy_kcal"]


def frames(p, n_small=200):
    """Given: the training products with saturated fat and FEATURES; n_small of them drawn (random_state 0) to fit,
    the others to validate."""
    d = labdata.complete(labdata.split(p)[0], FEATURES + ["saturated_fat"])
    small = d.sample(n_small, random_state=0)
    return small, d.drop(small.index)


def ridge_closed_form(X, y, lam):
    """Centre X (column means) and y; w = (Xc^T Xc + lam I)^(-1) Xc^T yc, solved with np.linalg.solve; then
    b = mean(y) - mean(X) . w. Return (b, w)."""
    # TODO 8.1: Ridge from its formula
    raise NotImplementedError("TODO 8.1")


def ridge_path(Z, y, alphas):
    """An array of shape (len(alphas), number of columns): Ridge(alpha).fit(Z, y).coef_ for each alpha."""
    # TODO 8.2: The ridge path: every weight shrinks smoothly
    raise NotImplementedError("TODO 8.2")


def soft_threshold(z, t):
    """Element-wise sign(z) * max(|z| - t, 0)."""
    # TODO 8.3: Soft thresholding: the lasso's basic move
    raise NotImplementedError("TODO 8.3")


def lasso_counts(Z, y, alphas):
    """A list: the number of non-zero coef_ of Lasso(alpha=a, max_iter=50000) fitted to Z, y, for each a."""
    # TODO 8.4: The lasso path: weights reach exactly zero
    raise NotImplementedError("TODO 8.4")


def compare_small(small, valid, degree=3):
    """{"least squares", "ridge", "lasso"}: validation RMSE of make_pipeline(PolynomialFeatures(degree,
    include_bias=False), StandardScaler(), model) fitted to small, with model LinearRegression(),
    RidgeCV(alphas=np.logspace(-3, 3, 25)) or LassoCV(alphas=np.logspace(-3, 1, 20), cv=KFold(5, shuffle=True,
    random_state=0), max_iter=50000). Also "ridge alpha" and "lasso alpha": the penalties CV chose, and
    "lasso non-zero": how many of the weights the lasso kept."""
    # TODO 8.5: Few products, many features: least squares against ridge and lasso
    raise NotImplementedError("TODO 8.5")


def elastic_counts(Z, y, alpha, ratios):
    """A list: non-zero coef_ of ElasticNet(alpha=alpha, l1_ratio=r, max_iter=50000) for each r in ratios."""
    # TODO 8.6: The elastic net: between ridge and lasso
    raise NotImplementedError("TODO 8.6")


def logistic_l1_counts(X, y, Cs):
    """A list: the number of non-zero coefficients of make_pipeline(StandardScaler(), LogisticRegression(C=C,
    l1_ratio=1, solver="liblinear")) fitted to X, y, for each C. (C is the inverse of the penalty: small C, strong
    penalty.)"""
    # TODO 8.7: Regularised logistic regression: C
    raise NotImplementedError("TODO 8.7")
