"""forests.py (Lab 7): bagging and random forests. The Nutri-Score grade again.

In Machine Learning, Lab 10, one decision tree of depth 6 put about three products in four in the right Nutri-Score grade,
and a deeper tree did worse: a single tree is unstable, and its variance is high. Averaging many trees, each grown
on a bootstrap sample of the products (bagging), cuts the variance; choosing among a few random features at every
split (a random forest) makes the trees less alike, and cuts it further.

    FEATURES                       energy_kcal, saturated_fat, sugars, salt, protein, fibre (fibre may be missing)
    frames(p)                      (X_fit, y_fit, X_val, y_val): the grades a to e (given, as in Machine Learning Lab 10)
    bootstrap(n, rng)              n row numbers drawn with replacement, and the rows left out (out of bag)
    bagged_trees(X, y, B, seed)    B full trees, each on its own bootstrap sample, with their out-of-bag rows
    vote(trees, X)                 the majority grade of the trees for each row
    oob_accuracy(trees, oobs, X, y)  each product judged only by the trees that never saw it
    agreement(model, X)            how often two trees of a forest give the same grade (mean over pairs)
    max_features_table(Xa, ya, Xv, yv)   forests with 1, 2, 3 and all 6 features at a split
    compare(Xa, ya, Xv, yv)        one tree, bagging, a random forest and extra trees: accuracy and time
"""
import os
import sys
import time
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.ensemble import BaggingClassifier, ExtraTreesClassifier, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["energy_kcal", "saturated_fat", "sugars", "salt", "protein", "fibre"]


def frames(p):
    """Given: as in Machine Learning Lab 10: training products with a grade and the first five FEATURES (fibre may be
    missing), split 75 : 25 (random_state 0)."""
    d = labdata.complete(labdata.split(p)[0], FEATURES[:5])
    d = d[d["nutriscore_grade"].notna()]
    Xa, Xv, ya, yv = train_test_split(d[FEATURES], d["nutriscore_grade"].astype(str).to_numpy(), test_size=0.25,
                                      random_state=0)
    return Xa, ya, Xv, yv


def bootstrap(n, rng):
    """(idx, oob): idx = rng.integers(0, n, n), n draws with replacement; oob = the sorted row numbers not drawn."""
    # TODO 7.1: The bootstrap: n draws with replacement, and who is left out
    raise NotImplementedError("TODO 7.1")


def bagged_trees(X, y, B, seed=0):
    """With rng = np.random.default_rng(seed): B times, draw a bootstrap and fit DecisionTreeClassifier(random_state=0)
    to those rows (a full tree, no limit on depth). Return (trees, oobs): the B trees and their out-of-bag rows."""
    # TODO 7.2: Bagging: B trees on B bootstrap samples
    raise NotImplementedError("TODO 7.2")


def vote(trees, X):
    """For each row, the grade predicted by most trees (ties: the first in alphabetical order)."""
    # TODO 7.3: The vote
    raise NotImplementedError("TODO 7.3")


def oob_accuracy(trees, oobs, X, y):
    """For each row i, the vote of the trees whose oob holds i (rows that no tree left out are skipped); the share
    of those rows whose vote is right."""
    # TODO 7.4: Out-of-bag accuracy: a validation set for free
    raise NotImplementedError("TODO 7.4")


def agreement(model, X):
    """The trees of a fitted forest (model.estimators_) each predict every row of X (as a NumPy array); for every
    pair of trees, the share of rows on which they agree; the mean over pairs."""
    # TODO 7.5: How alike are the trees?
    raise NotImplementedError("TODO 7.5")


def max_features_table(Xa, ya, Xv, yv):
    """A DataFrame, index max_features 1, 2, 3, 6 (named "max_features"), columns "oob" (oob_score_), "validation"
    (accuracy) and "agreement" (on Xv), for RandomForestClassifier(100, max_features=m, oob_score=True,
    random_state=0, n_jobs=-1)."""
    # TODO 7.6: Fewer features at a split: less alike, a better vote
    raise NotImplementedError("TODO 7.6")


def compare(Xa, ya, Xv, yv):
    """A DataFrame, index "one tree", "bagging", "random forest", "extra trees", columns "validation" and "seconds"
    (time to fit): DecisionTreeClassifier(random_state=0); BaggingClassifier(DecisionTreeClassifier(), 300,
    random_state=0, n_jobs=-1); RandomForestClassifier(300, random_state=0, n_jobs=-1); ExtraTreesClassifier(300,
    random_state=0, n_jobs=-1)."""
    # TODO 7.7: One tree against three ensembles
    raise NotImplementedError("TODO 7.7")
