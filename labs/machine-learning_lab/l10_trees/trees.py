"""trees.py (Lab 10): decision trees. Can a tree rediscover the Nutri-Score?

The Nutri-Score is itself a table of thresholds: points for energy, sugars, saturated fat and salt above set
levels, points back for fibre, protein and fruit and vegetables. A decision tree learns thresholds from data, so it
is a natural model here, and its rules can be read and compared with the official ones.

    FEATURES                       energy_kcal, saturated_fat, sugars, salt, protein, fibre (fibre may be missing)
    frames(p, target)              (X_fit, y_fit, X_val, y_val) of the training products (given)
    gini(y), entropy(y)            the impurity of a set of labels
    best_split(x, y)               (threshold, decrease of Gini impurity) of the best split on one feature
    grade_tree(X, y, depth)        DecisionTreeClassifier(max_depth=depth, random_state=0), fitted
    pruned_tree(X, y)              the tree pruned with the ccp_alpha that 5-fold CV prefers
    score_r2_by_depth(...)         R-squared of regression trees for the Nutri-Score points, by depth
    importances(model, X, y)       impurity-based and permutation importances, side by side
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["energy_kcal", "saturated_fat", "sugars", "salt", "protein", "fibre"]


def frames(p, target="grade"):
    """Given: training products with a grade and the first five FEATURES (fibre may be missing), split 75 : 25
    (random_state 0) into a part to fit and a part to validate. target "grade": the letters a to e; "score": the
    Nutri-Score points (a number, lower is better)."""
    d = labdata.complete(labdata.split(p)[0], FEATURES[:5])
    d = d[d["nutriscore_grade"].notna()]
    y = d["nutriscore_grade"].astype(str) if target == "grade" else d["nutriscore_score"].astype(float)
    Xa, Xv, ya, yv = train_test_split(d[FEATURES], y.to_numpy(), test_size=0.25, random_state=0)
    return Xa, ya, Xv, yv


def gini(y):
    """1 - sum over classes of (share of the class)^2."""
    # TODO 10.1: Impurity: Gini and entropy
    raise NotImplementedError("TODO 10.1")


def entropy(y):
    """- sum over classes of share * log2(share)."""
    _, n = np.unique(np.asarray(y), return_counts=True)
    q = n / n.sum()
    return float(-np.sum(q * np.log2(q)))


def best_split(x, y):
    """Try every threshold halfway between two neighbouring distinct values of x (rows where x is missing left
    out). For x <= t on the left, the decrease is gini(all) - (n_left gini(left) + n_right gini(right)) / n.
    Return (t, decrease) of the largest decrease."""
    # TODO 10.2: The best split on one feature, by trying them all
    raise NotImplementedError("TODO 10.2")


def grade_tree(X, y, depth):
    """DecisionTreeClassifier(max_depth=depth, random_state=0) fitted to X, y. (Missing fibre is allowed: the tree
    learns which side the products without it go to.)"""
    # TODO 10.3: A tree for the five grades
    raise NotImplementedError("TODO 10.3")


def pruned_tree(X, y):
    """The cost-complexity pruning path of a full tree (DecisionTreeClassifier(random_state=0)
    .cost_complexity_pruning_path(X, y)); for every 10th of its ccp_alphas, the mean 5-fold accuracy
    (StratifiedKFold(5, shuffle=True, random_state=0)) of DecisionTreeClassifier(ccp_alpha=a, random_state=0);
    the tree with the best of these alphas, fitted to X, y."""
    # TODO 10.4: Grow fully, then prune back: ccp_alpha chosen by CV
    raise NotImplementedError("TODO 10.4")


def score_r2_by_depth(Xa, ya, Xv, yv, depths):
    """A Series, index depths (named "depth"): validation R-squared of DecisionTreeRegressor(max_depth=d,
    random_state=0) of the Nutri-Score points."""
    # TODO 10.5: Regression trees: a number instead of a class
    raise NotImplementedError("TODO 10.5")


def importances(model, X, y):
    """A DataFrame, index the columns of X, with "impurity" (model.feature_importances_) and "permutation" (the
    mean drop of accuracy of permutation_importance(model, X, y, n_repeats=10, random_state=0)), sorted by
    "permutation", largest first."""
    # TODO 10.6: Which features matter: two answers
    raise NotImplementedError("TODO 10.6")
