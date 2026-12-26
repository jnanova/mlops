"""validate.py (Lab 9): cross-validation, groups and leakage; searching for settings; nested cross-validation.

One split into training and validation parts gives one number, and a different split gives another. k-fold
cross-validation uses every product for validation once and shows how much the number varies. It is honest only if
each fold is like new data: products of one brand are near-copies of each other, and any step that learns from the
data (scaling, choosing features, choosing settings) must be fitted inside the folds.

    frames(p)                          X, y (NOVA 4) and groups (brand) of the training products (given)
    cv_scores(model, X, y, cv, groups) the accuracy on each fold (cross_val_score)
    fold_shares(y, cv)                 the share of class 1 in the validation part of each fold
    grouped_vs_random(model, X, y, groups)   mean accuracy with KFold and with GroupKFold by brand
    leak_by_selection(n, d, k, seed)   accuracy on pure noise: features chosen before CV, and inside CV
    grid_search(X, y)                  GridSearchCV of a scaled k-NN over k and the kind of weights, fitted
    random_search(X, y)                RandomizedSearchCV of logistic regression over C, fitted
    nested(X, y)                       the outer scores of nested cross-validation of grid_search's search
"""
import os
import sys

import numpy as np
from scipy.stats import loguniform
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import (GridSearchCV, GroupKFold, KFold, RandomizedSearchCV, StratifiedKFold,
                                     cross_val_score)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
import mlhelp  # noqa: E402

FEATURES = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]
STRAT = StratifiedKFold(5, shuffle=True, random_state=0)


def frames(p):
    """Given: the training products with NOVA and FEATURES; y = 1 for NOVA 4; groups = brand_key, or the product's
    own code when the brand is not known (a group of one)."""
    d = labdata.complete(labdata.split(p)[0], FEATURES)
    d = d[d["nova_group"].notna()]
    return d[FEATURES], (d["nova_group"] == 4).astype(int).to_numpy(), d["brand_key"].fillna(d["code"]).to_numpy()


def cv_scores(model, X, y, cv, groups=None):
    """cross_val_score(model, X, y, cv=cv, groups=groups): the accuracy on each fold, an array."""
    # TODO 9.1: k-fold cross-validation
    raise NotImplementedError("TODO 9.1")


def fold_shares(y, cv):
    """A list: for each (train, valid) of cv.split(np.zeros(len(y)), y), the mean of y[valid]."""
    # TODO 9.2: What stratification keeps steady
    raise NotImplementedError("TODO 9.2")


def grouped_vs_random(model, X, y, groups):
    """{"random": mean accuracy with KFold(5, shuffle=True, random_state=0), "grouped": mean accuracy with
    GroupKFold(5) and the groups}."""
    # TODO 9.3: Brands: near-copies across folds flatter the score
    raise NotImplementedError("TODO 9.3")


def leak_by_selection(n=100, d=2000, k=20, seed=0):
    """Pure noise: X = mlhelp.cube(n, d, seed), y = the first n // 2 rows 1, the rest 0 (no link to X at all).
    "outside": choose the k features most linked to y with SelectKBest(f_classif, k=k) on ALL rows, then
    cross-validate LogisticRegression() on them. "inside": cross-validate make_pipeline(SelectKBest(f_classif,
    k=k), LogisticRegression()), so that the choice is made again inside each fold. Both with STRAT; return the
    two mean accuracies as {"outside", "inside"}."""
    # TODO 9.4: A leak: choosing features before cross-validation
    raise NotImplementedError("TODO 9.4")


def grid_search(X, y):
    """GridSearchCV(make_pipeline(StandardScaler(), KNeighborsClassifier()), the grid n_neighbors in [1, 3, 5, 9,
    15, 25, 45] and weights in ["uniform", "distance"], cv=STRAT), fitted to X, y."""
    # TODO 9.5: Grid search over two settings
    raise NotImplementedError("TODO 9.5")


def random_search(X, y):
    """RandomizedSearchCV of make_pipeline(FunctionTransformer(np.log1p), StandardScaler(),
    LogisticRegression(max_iter=1000)) over C drawn from loguniform(1e-3, 1e3), n_iter=20, cv=STRAT,
    random_state=0, fitted to X, y."""
    # TODO 9.6: Random search over a setting on a log scale
    raise NotImplementedError("TODO 9.6")


def nested(X, y):
    """The accuracy on each outer fold of KFold(5, shuffle=True, random_state=1) of the whole search of grid_search
    (unfitted: make it again), so that the settings are chosen without seeing the outer validation part."""
    # TODO 9.7: Nested cross-validation: an honest score for the search itself
    raise NotImplementedError("TODO 9.7")
