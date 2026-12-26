"""api.py (Lab 1): the estimator interface of scikit-learn, on data whose truth is known.

Every model of scikit-learn is an estimator: you make it with its settings (hyper-parameters), fit it to data with
fit(X, y), which returns the estimator itself, and then use it with predict(X) and score(X, y). What it learnt is
kept in attributes whose names end with an underscore (coef_, intercept_, mean_). X is always a 2-D table (n rows,
d columns); y is 1-D. The data of this lab come from mlhelp.curve: y = sin(2 pi x) + noise, so the true curve is
known and every fit can be compared with the truth.

    make_split(n, seed)               X, y from mlhelp.curve, split 75 : 25 into training and test parts
    fit_line(X, y)                    a LinearRegression fitted to X, y
    MeanRegressor                     an estimator of your own: predicts the mean of the training targets
    errors_by_degree(Xtr, ytr, Xte, yte, degrees)   training and test RMSE of a polynomial of each degree
    fresh_copy(model)                 an unfitted copy of a model, with the same settings (sklearn.base.clone)
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.linear_model import LinearRegression
from sklearn.metrics import root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.utils.validation import check_is_fitted

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import mlhelp  # noqa: E402


def make_split(n=20, seed=0):
    """(X_train, X_test, y_train, y_test): n points from mlhelp.curve(n, noise=0.3, seed=seed), split with
    train_test_split, a quarter for testing, random_state=0."""
    # TODO 1.1: Data with a known truth, split into training and test parts
    raise NotImplementedError("TODO 1.1")


def fit_line(X, y):
    """A LinearRegression fitted to X, y. (fit returns the estimator, so one line is enough.)"""
    # TODO 1.2: Make an estimator, fit it, and return it
    raise NotImplementedError("TODO 1.2")


class MeanRegressor(RegressorMixin, BaseEstimator):
    """The simplest regressor: it ignores X and predicts the mean of the training targets. It follows the rules of
    scikit-learn: settings in __init__ only (here none), what is learnt in an attribute ending with _ (mean_), fit
    returns self, predict returns one value per row of X. RegressorMixin gives score(X, y), the R-squared."""

    def fit(self, X, y):
        # TODO 1.3: An estimator of your own: fit learns mean_ and returns self
        raise NotImplementedError("TODO 1.3")

    def predict(self, X):
        check_is_fitted(self)                    # raises NotFittedError if fit has not been called
        # TODO 1.4: predict: one value per row of X
        raise NotImplementedError("TODO 1.4")


def poly_model(degree):
    """A polynomial of the given degree in x, fitted by least squares. x is standardised before its powers are
    taken, so that the columns x, x^2, ..., x^9 are not nearly equal (Lab 2 opens up how this is made, and why)."""
    return make_pipeline(StandardScaler(), PolynomialFeatures(degree, include_bias=False), LinearRegression())


def errors_by_degree(Xtr, ytr, Xte, yte, degrees):
    """A DataFrame with one row per degree (index named "degree") and columns "train" and "test": the root mean
    squared error of poly_model(degree), fitted on the training part, on each part."""
    # TODO 1.5: Training and test error of models of growing complexity
    raise NotImplementedError("TODO 1.5")


def fresh_copy(model):
    """An unfitted copy of model with the same settings."""
    # TODO 1.6: clone: the same settings, nothing learnt
    raise NotImplementedError("TODO 1.6")
