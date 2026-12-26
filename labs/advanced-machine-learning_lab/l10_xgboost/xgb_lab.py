"""xgb_lab.py (Lab 10): XGBoost, from its formulas to its library. Saturated fat, with fibre (often missing).

XGBoost grows each tree to minimise a second-order (Taylor) approximation of the loss, with a penalty on the
leaves. For a leaf holding rows with gradients g_i and Hessians h_i (sums G and H) the best weight is -G / (H +
lambda), and a split is worth its gain
    gain = 1/2 [ G_L^2 / (H_L + lambda) + G_R^2 / (H_R + lambda) - (G_L + G_R)^2 / (H_L + H_R + lambda) ] - gamma.
(XGBoost's own reports print the gain without the 1/2 and the gamma.) The file is called xgb_lab.py so that it
does not hide the library xgboost.

    FEATURES                       the six nutrients of Lab 9 and fibre (missing for many products)
    frames(p)                      (X_fit, y_fit, X_val, y_val) as DataFrames (given)
    grad_hess(y, F, loss)          g and h of the squared loss or the log loss at the current predictions F
    leaf_weight(G, H, lam)         -G / (H + lam)
    split_gain(GL, HL, GR, HR, lam, gamma)   the gain of a split
    best_split(x, g, h, lam)       (threshold, gain, left weight, right weight) of the best split on one feature
    early_stopped(Xa, ya)          XGBRegressor stopped by a slice of the training part, not by the validation part
    missing_table(...)             fibre left missing (XGBoost learns where to send it) against fibre filled in
    penalty_table(...)             reg_lambda and gamma: how many leaves, how large, and validation R squared
"""
import os
import sys

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["fat", "carbohydrates", "sugars", "protein", "salt", "energy_kcal", "fibre"]


def frames(p):
    """Given: the products of Lab 9 (the same split), with fibre added as a seventh column, missing where the label
    does not give it."""
    d = labdata.complete(labdata.split(p)[0], FEATURES[:6] + ["saturated_fat"])
    Xa, Xv, ya, yv = train_test_split(d[FEATURES], d["saturated_fat"].to_numpy(), test_size=0.25, random_state=0)
    return Xa, ya, Xv, yv


def grad_hess(y, F, loss="squared"):
    """The derivatives of the loss with respect to the prediction F, row by row. loss "squared", (y - F)^2 / 2:
    g = F - y, h = 1. loss "logistic" (y in {0, 1}, F the log-odds): p = 1 / (1 + exp(-F)), g = p - y,
    h = p (1 - p). Return (g, h), two arrays."""
    # TODO 10.1: Gradients and Hessians
    raise NotImplementedError("TODO 10.1")


def leaf_weight(G, H, lam):
    """The weight that minimises G w + (H + lam) w^2 / 2."""
    # TODO 10.2: The best weight of a leaf
    raise NotImplementedError("TODO 10.2")


def split_gain(GL, HL, GR, HR, lam, gamma=0.0):
    """1/2 [GL^2 / (HL + lam) + GR^2 / (HR + lam) - (GL + GR)^2 / (HL + HR + lam)] - gamma."""
    # TODO 10.3: The gain of a split
    raise NotImplementedError("TODO 10.3")


def best_split(x, g, h, lam=1.0):
    """Sort the rows by x; for every threshold halfway between neighbouring distinct values, rows with x below it go
    left. Use running sums (np.cumsum) of g and h, not a loop over the rows for each threshold. Return
    (threshold, gain, weight of the left leaf, weight of the right leaf) for the largest gain."""
    # TODO 10.4: Exact greedy split finding, with running sums
    raise NotImplementedError("TODO 10.4")


def early_stopped(Xa, ya):
    """Split (Xa, ya) 80 : 20 (train_test_split, random_state=1) into a part to grow on and a part to stop by. Fit
    XGBRegressor(n_estimators=3000, learning_rate=0.05, max_depth=4, early_stopping_rounds=100, random_state=0)
    with eval_set=[(stop part)] and verbose=False. Return the model (its best_iteration says where it stopped)."""
    # TODO 10.5: Early stopping: let a held-back slice decide how many trees
    raise NotImplementedError("TODO 10.5")


def missing_table(Xa, ya, Xv, yv, n_trees=400):
    """A DataFrame, index "left missing", "filled with the median", "filled with 0", "fibre dropped", column "R2" (on
    the validation part) of XGBRegressor(n_estimators=n_trees, learning_rate=0.05, max_depth=4, random_state=0). The
    median is the median fibre of Xa."""
    # TODO 10.6: Missing values: let the trees decide where they go
    raise NotImplementedError("TODO 10.6")


SETTINGS = [(0.0, 0.0), (1.0, 0.0), (10.0, 0.0), (100.0, 0.0), (1.0, 10.0), (1.0, 100.0), (1.0, 1000.0)]


def penalty_table(Xa, ya, Xv, yv, settings=SETTINGS):
    """A DataFrame, one row for each (reg_lambda, gamma) of settings (a MultiIndex with those two names), columns
    "leaves" (the number of leaves of all the trees: the rows of get_booster().trees_to_dataframe() whose Feature is
    "Leaf"), "mean_leaf" (the mean absolute weight of those leaves, which that table keeps in its column "Gain") and
    "R2" (validation), for XGBRegressor(n_estimators=400, learning_rate=0.05, max_depth=6, reg_lambda=lam,
    gamma=gamma, random_state=0)."""
    # TODO 10.7: The penalties: lambda shrinks the leaves, gamma prunes the splits
    raise NotImplementedError("TODO 10.7")
