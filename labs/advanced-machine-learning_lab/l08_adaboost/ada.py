"""ada.py (Lab 8): AdaBoost, by hand. Is a product graded D or E by the Nutri-Score?

Bagging averages strong, unstable trees grown independently. Boosting does the opposite: it grows weak learners
(here stumps, trees with a single split) one after another, each trained on the products that the ones before got
wrong, weighted more heavily. The final model is a weighted vote. Labels are +1 (D or E) and -1 (A, B or C).

    FEATURES                       energy_kcal, saturated_fat, sugars, salt, protein, fibre (fibre may be missing)
    frames(p)                      (X_fit, y_fit, X_val, y_val), y in {-1, +1} (given)
    stump_fit(x, y, w)             on one feature: the threshold and sign with the smallest weighted error
    adaboost(X, y, M)              M rounds: stumps, their votes alpha and their weighted errors
    adaboost_predict(stumps, alphas, X)   the sign of the weighted vote
    staged_errors(...)             training and validation error after 1, 2, ..., M rounds
    flipped_weight(X, y, M, share, seed)  how much of the weight ends on labels that were flipped on purpose
"""
import os
import sys

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["energy_kcal", "saturated_fat", "sugars", "salt", "protein", "fibre"]


def frames(p):
    """Given: the products of Lab 7, with y = +1 for grade D or E and -1 for A, B or C."""
    d = labdata.complete(labdata.split(p)[0], FEATURES[:5])
    d = d[d["nutriscore_grade"].notna()]
    y = np.where(d["nutriscore_grade"].astype(str).isin(["d", "e"]), 1, -1)
    Xa, Xv, ya, yv = train_test_split(d[FEATURES], y, test_size=0.25, random_state=0)
    return Xa, ya, Xv, yv


def stump_fit(x, y, w):
    """For one feature x (no missing values), labels y in {-1, +1} and weights w (summing to 1): try every threshold
    t halfway between neighbouring distinct values, and both signs s: predict s for x > t and -s otherwise. Return
    (t, s, err) with the smallest weighted error err = sum of w where the prediction is wrong."""
    # TODO 8.1: The best stump on one feature, under weights
    raise NotImplementedError("TODO 8.1")


def adaboost(X, y, M):
    """Start with equal weights w = 1/n. In each of M rounds: fit DecisionTreeClassifier(max_depth=1,
    random_state=0) with sample_weight=w; err = the weight of the rows it gets wrong; alpha = log((1 - err) / err) / 2;
    multiply w by exp(-alpha y h(x)) and divide by its sum. Return (stumps, alphas, errs), three lists."""
    # TODO 8.2: AdaBoost: reweight, refit, and give each stump its say
    raise NotImplementedError("TODO 8.2")


def adaboost_predict(stumps, alphas, X):
    """sign of the sum over m of alpha_m h_m(x) (0 counts as +1)."""
    # TODO 8.3: The weighted vote
    raise NotImplementedError("TODO 8.3")


def staged_errors(stumps, alphas, Xa, ya, Xv, yv):
    """Two arrays of length M: the error rate on (Xa, ya) and on (Xv, yv) of the vote of the first m stumps, for
    m = 1 ... M. (Keep a running sum of alpha h(x): do not vote again from the start each time.)"""
    # TODO 8.4: Error, round by round
    raise NotImplementedError("TODO 8.4")


def flipped_weight(X, y, M=100, share=0.1, seed=0):
    """Flip the labels of a random share of the rows (rng = np.random.default_rng(seed), rng.choice without
    replacement), run M rounds of AdaBoost (the loop of adaboost, keeping the final weights w), and return the
    share of the total final weight that sits on the flipped rows."""
    # TODO 8.5: Boosting and noisy labels: where the weight goes
    raise NotImplementedError("TODO 8.5")
