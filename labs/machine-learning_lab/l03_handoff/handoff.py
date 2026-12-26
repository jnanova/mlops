"""handoff.py (Lab 3): the data set arrives; the test set is locked; the first model on real data.

Release 1 of the data set (made in Session 4 of Data Wrangling and Visualisation) is one table of 10,600
packaged foods sold in India, clean but not preprocessed. Before any model is fitted, about a fifth of the products
is set aside as the test set, chosen by the barcode alone, and it is not looked at again until a model is final.
The first model: energy on the label from fat, carbohydrates and protein. Indian labels compute energy with the
factors 9, 4 and 4 kcal per gram, so the truth is almost known, and the products whose label disagrees stand out.

    is_test(code)                 True when crc32(code) % 5 == 0 (zlib.crc32 of the code's UTF-8 bytes)
    energy_model(train)           LinearRegression of energy_kcal on fat, carbohydrates, protein
    residuals(model, df)          energy_kcal minus the prediction, as a Series with the index of df
    worst(df, res, n)             the n products with the largest absolute residual
    robust_model(train)           the same model with the Huber loss: HuberRegressor(max_iter=1000)
    test_once(model, test)        {"RMSE", "MAE", "R2"} of the model on the test set
"""
import os
import sys
import zlib

import pandas as pd
from sklearn.linear_model import HuberRegressor, LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
MACROS = ["fat", "carbohydrates", "protein"]


def is_test(code):
    """True for the products of the locked test set."""
    # TODO 3.1: Lock the test set: chosen by the barcode, never by the rows' order
    raise NotImplementedError("TODO 3.1")


def energy_model(train):
    """LinearRegression of energy_kcal on MACROS, fitted on the training products."""
    # TODO 3.2: The first model on the data set: energy from the three macronutrients
    raise NotImplementedError("TODO 3.2")


def residuals(model, df):
    """energy_kcal - prediction, a Series with the index of df, named "residual"."""
    # TODO 3.3: Residuals
    raise NotImplementedError("TODO 3.3")


def worst(df, res, n=10):
    """The columns code, product_name, energy_kcal, energy_mismatch of the n products with the largest absolute
    residual, with the residual as a last column "residual", largest first."""
    # TODO 3.4: The products the model cannot explain
    raise NotImplementedError("TODO 3.4")


def robust_model(train):
    """HuberRegressor(max_iter=1000) of energy_kcal on MACROS: squared loss for small residuals, absolute loss for
    large ones, so that a few wrong labels pull the line less."""
    # TODO 3.5: A loss that is not fooled by a few wrong labels
    raise NotImplementedError("TODO 3.5")


def test_once(model, test):
    """The model's RMSE, MAE and R-squared on the test set, as a dict with those keys (floats)."""
    # TODO 3.6: Open the test set once, for the final model
    raise NotImplementedError("TODO 3.6")
