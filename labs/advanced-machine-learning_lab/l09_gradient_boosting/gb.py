"""gb.py (Lab 9): gradient boosting, built from first principles. Saturated fat from six nutrients.

Gradient boosting builds a model F(x) as a sum of small trees. Each new tree is fitted to the negative gradient
of the loss at the current predictions (the pseudo-residuals) and added with a small step, the learning rate. For
the squared loss the pseudo-residuals are just the residuals y - F(x): each tree fixes part of what the trees
before it left wrong.

    FEATURES                       fat, carbohydrates, sugars, protein, salt, energy_kcal
    frames(p)                      (X_fit, y_fit, X_val, y_val): saturated fat (given)
    gb_fit(X, y, M, lr, depth)     (f0, trees): gradient boosting for the squared loss
    gb_predict(f0, trees, lr, X)   f0 + lr times the sum of the trees
    staged_r2(f0, trees, lr, X, y) R squared after 1, 2, ..., M trees
    lr_table(Xa, ya, Xv, yv)       for each learning rate: the best number of trees and the best validation R squared
    gb_fit_absolute(X, y, M, lr, depth)  gradient boosting for the absolute loss: signs, and medians in the leaves
    gb_fit_logistic(X, y, M, lr, depth)  gradient boosting for the log loss (y in {0, 1}): Newton steps in the leaves
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["fat", "carbohydrates", "sugars", "protein", "salt", "energy_kcal"]


def frames(p):
    """Given: the training products with saturated fat and all of FEATURES, split 75 : 25 (random_state 0)."""
    d = labdata.complete(labdata.split(p)[0], FEATURES + ["saturated_fat"])
    Xa, Xv, ya, yv = train_test_split(d[FEATURES].to_numpy(), d["saturated_fat"].to_numpy(), test_size=0.25,
                                      random_state=0)
    return Xa, ya, Xv, yv


def gb_fit(X, y, M=100, lr=0.1, depth=3):
    """f0 = the mean of y; F = f0 at every row. M times: r = y - F; fit DecisionTreeRegressor(max_depth=depth,
    random_state=0) to (X, r); F += lr * tree.predict(X). Return (f0, trees)."""
    # TODO 9.1: Boosting for the squared loss: fit the residuals, take a small step
    raise NotImplementedError("TODO 9.1")


def gb_predict(f0, trees, lr, X):
    """f0 + lr * (sum of tree.predict(X))."""
    # TODO 9.2: The prediction: a sum of small trees
    raise NotImplementedError("TODO 9.2")


def staged_r2(f0, trees, lr, X, y):
    """An array: R squared (1 - sum of squared errors / sum of squares about the mean of y) of the model with the
    first m trees, m = 1 ... M, using a running sum."""
    # TODO 9.3: R squared, tree by tree
    raise NotImplementedError("TODO 9.3")


def lr_table(Xa, ya, Xv, yv, lrs=(1.0, 0.3, 0.1, 0.03), M=600):
    """A DataFrame, index the learning rates (named "lr"), columns "best_trees" (the m with the largest validation R
    squared) and "best_r2" (that R squared), from gb_fit(Xa, ya, M, lr) and staged_r2 on (Xv, yv)."""
    # TODO 9.4: Shrinkage: smaller steps, more trees, a better model
    raise NotImplementedError("TODO 9.4")


def gb_fit_absolute(X, y, M=100, lr=0.1, depth=3):
    """The absolute loss |y - F|: f0 = the median of y. Each round: the pseudo-residuals are sign(y - F); fit the tree
    to them; then replace the value of each leaf by the median of the residuals y - F of the rows in that leaf (find a
    row's leaf with tree.apply(X), set it in tree.tree_.value[leaf, 0, 0]); F += lr * tree.predict(X). Return
    (f0, trees)."""
    # TODO 9.5: Another loss: the absolute error, robust to label errors
    raise NotImplementedError("TODO 9.5")


def gb_fit_logistic(X, y, M=100, lr=0.1, depth=3):
    """The log loss, y in {0, 1}, F the log-odds: f0 = log(q / (1 - q)), q the share of 1s. Each round:
    p = 1 / (1 + exp(-F)); fit the tree to r = y - p; set each leaf to the Newton step sum(r) / sum(p (1 - p)) over
    its rows; F += lr * tree.predict(X). Return (f0, trees); the probability is 1 / (1 + exp(-gb_predict(...)))."""
    # TODO 9.6: Classification: boosting the log-odds
    raise NotImplementedError("TODO 9.6")
