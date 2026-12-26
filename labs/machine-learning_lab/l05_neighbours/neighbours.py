"""neighbours.py (Lab 5): nearest neighbours. Is a product ultra-processed (NOVA group 4)?

NOVA sorts foods by how much they are processed; group 4 is "ultra-processed". The group is decided from the
ingredients, not the nutrients, so the link between nutrients and NOVA 4 is loose and not linear: a good case for
a method that looks at similar products instead of fitting a formula.

    FEATURES                         energy_kcal and six nutrients (fat, saturated_fat, carbohydrates, sugars,
                                     protein, salt)
    frames(p)                        (X_train, y_train, X_test, y_test), y = 1 for NOVA group 4 (given)
    distances(A, b)                  the Euclidean distance of each row of A to the point b
    knn_vote(Xtr, ytr, Xq, k)        the majority label of the k nearest training points, for each row of Xq
    raw_and_scaled(Xa, ya, Xv, yv, k)   validation accuracy of k-NN on raw features, and after StandardScaler
    accuracy_by_k(Xa, ya, Xv, yv, ks)   validation accuracy of the scaled k-NN for each k (a Series)
    sat_fat_regressors(...)          RMSE of k-NN regression of saturated fat, uniform and distance weights
    similar_products(p, code, k)     the k products whose nutrients are nearest to those of one product
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, root_mean_squared_error
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor, NearestNeighbors
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]


def frames(p):
    """Given: products with a NOVA group and all of FEATURES, split by the locked test set; y = 1 for NOVA 4."""
    train, test = labdata.split(labdata.complete(p[p["nova_group"].notna()], FEATURES))
    return (train[FEATURES], (train["nova_group"] == 4).astype(int).to_numpy(),
            test[FEATURES], (test["nova_group"] == 4).astype(int).to_numpy())


def distances(A, b):
    """sqrt(sum((A - b)^2)) along each row, with NumPy broadcasting (no loop)."""
    # TODO 5.1: Distances to every training point at once
    raise NotImplementedError("TODO 5.1")


def knn_vote(Xtr, ytr, Xq, k):
    """For each row q of Xq: the labels of the k training rows nearest to q (np.argsort with kind="stable"), and
    the most common of them (np.bincount, then argmax). An int array, one label per row of Xq."""
    # TODO 5.2: k-NN by hand: find the k nearest, take a vote
    raise NotImplementedError("TODO 5.2")


def raw_and_scaled(Xa, ya, Xv, yv, k=5):
    """(accuracy of KNeighborsClassifier(k) on the raw features, accuracy of make_pipeline(StandardScaler(),
    KNeighborsClassifier(k))), both fitted on (Xa, ya) and measured on (Xv, yv)."""
    # TODO 5.3: Distances need comparable units: scale first
    raise NotImplementedError("TODO 5.3")


def accuracy_by_k(Xa, ya, Xv, yv, ks):
    """A Series, index ks (named "k"), of the validation accuracy of the scaled k-NN of 5.3 for each k."""
    # TODO 5.4: Choosing k on a validation set
    raise NotImplementedError("TODO 5.4")


def sat_fat_regressors(train, valid, cols, k=15):
    """{"uniform": RMSE, "distance": RMSE}: make_pipeline(StandardScaler(), KNeighborsRegressor(k, weights=w)) of
    saturated_fat on cols, fitted on train, measured on valid, for the two kinds of weights."""
    # TODO 5.5: k-NN for a number: the mean of the neighbours, plain or weighted
    raise NotImplementedError("TODO 5.5")


def similar_products(p, code, k=5):
    """The rows (columns code, product_name, food_group) of the k products nearest to the product with this code,
    in FEATURES standardised over the products that have all of them (labdata.complete), nearest first, the product
    itself left out. Use NearestNeighbors(n_neighbors=k + 1) on the standardised table."""
    # TODO 5.6: Products like this one
    raise NotImplementedError("TODO 5.6")
