"""curves.py (Lab 7): bias and variance measured; learning curves and validation curves.

Bias and variance are properties of a way of fitting, over all the training sets one might have drawn. With real
data we have one training set, so the first part uses mlhelp.curve, where new training sets can be drawn at will
and the truth is known. The second part draws the two curves that diagnose a model on real data: the learning curve
(error against the size of the training set) and the validation curve (error against a setting of the model).

    poly_model(degree)                    a polynomial of that degree, fitted by least squares (given)
    bias_variance(degree, n_sets, n, noise, seed)   {"bias2", "variance"} over n_sets training sets of size n
    bv_table(degrees, ...)                a DataFrame of bias2, variance and their sum, one row per degree
    learning(model, X, y, sizes)          a DataFrame: training size, training RMSE, validation RMSE (5-fold)
    validation(model, X, y, name, values) a DataFrame: setting, training RMSE, validation RMSE (5-fold)
    diagnose(train_rmse, valid_rmse, target)   "high variance", "high bias" or "good enough"
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, learning_curve, validation_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import mlhelp  # noqa: E402

GRID = np.linspace(0, 1, 101).reshape(-1, 1)
CV = KFold(5, shuffle=True, random_state=0)


def poly_model(degree):
    """x standardised, then its powers, then least squares (as in Lab 1)."""
    return make_pipeline(StandardScaler(), PolynomialFeatures(degree, include_bias=False), LinearRegression())


def bias_variance(degree, n_sets=200, n=20, noise=0.3, seed=0):
    """Fit poly_model(degree) to n_sets training sets mlhelp.curve(n, noise, seed=seed + i), i = 0, 1, ..., and
    predict on GRID. bias2: the mean over GRID of (mean prediction - f_true)^2. variance: the mean over GRID of the
    variance of the predictions (np.var over the sets)."""
    # TODO 7.1: Bias and variance, measured by drawing many training sets
    raise NotImplementedError("TODO 7.1")


def bv_table(degrees, n_sets=200, n=20, noise=0.3):
    """A DataFrame, index degrees (named "degree"), columns "bias2", "variance", "total" (their sum)."""
    # TODO 7.2: The trade-off as a table
    raise NotImplementedError("TODO 7.2")


def learning(model, X, y, sizes):
    """learning_curve(model, X, y, train_sizes=sizes, cv=CV, scoring="neg_root_mean_squared_error", shuffle=True,
    random_state=0) (shuffled, so that each smaller training set is a random part of the fold); a DataFrame
    with columns "size", "train", "valid": the training sizes and the mean RMSE over the folds (signs turned)."""
    # TODO 7.3: The learning curve
    raise NotImplementedError("TODO 7.3")


def validation(model, X, y, name, values):
    """validation_curve over the setting name (as in model.get_params()) taking values, cv=CV, RMSE; a DataFrame
    with columns "value", "train", "valid"."""
    # TODO 7.4: The validation curve
    raise NotImplementedError("TODO 7.4")


def diagnose(train_rmse, valid_rmse, target):
    """"high variance" if the validation error is more than 20% above the training error; else "high bias" if the
    validation error is above target; else "good enough"."""
    # TODO 7.5: Reading the curves
    raise NotImplementedError("TODO 7.5")
