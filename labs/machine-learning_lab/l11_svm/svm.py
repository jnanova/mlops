"""svm.py (Lab 11): support vector machines. Margins, kernels, and the grid of C and gamma.

Three problems. Sweet snacks against salty snacks from sugars and salt: two numbers, so the margin and the support
vectors can be drawn. Two rings in the plane (mlhelp.rings): no straight line separates them, a kernel does. NOVA 4
from seven nutrients: the RBF kernel's two settings, C and gamma, searched on a grid.

    snack_frames(p)                (X, y): log(1 + sugars), log(1 + salt) of sweet (y = 1) and salty (y = 0) snacks
    hinge(y, f), logistic_loss(y, f)   the two losses, for labels y in {-1, +1} and scores f
    linear_svm(X, y, C)            StandardScaler -> SVC(kernel="linear", C=C), fitted
    margin_and_support(model)      (width of the margin 2 / ||w||, number of support vectors)
    rings_three_ways(seed)         accuracy on fresh rings of a linear SVM, of a linear SVM on (x1, x2, x1^2 + x2^2),
                                   and of an RBF SVM
    rbf_grid(X, y, Cs, gammas)     mean 5-fold accuracy for every (C, gamma), as a table
    svr_support(X, y, epsilons)    support vectors of SVR for each width epsilon of the tube
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.svm import SVC, SVR

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
import mlhelp  # noqa: E402


def snack_frames(p):
    """Given: the training products of the food groups "Sugary snacks" (y = 1) and "Salty snacks" (y = 0) with
    sugars and salt given; the columns log1p_sugars and log1p_salt (a few products have very much salt, and the
    logarithm keeps them from squeezing all the others into a corner)."""
    d = labdata.split(p)[0]
    d = d[d["food_group"].astype(str).isin(["Sugary snacks", "Salty snacks"])].dropna(subset=["sugars", "salt"])
    X = pd.DataFrame({"log1p_sugars": np.log1p(d["sugars"]), "log1p_salt": np.log1p(d["salt"])})
    return X, (d["food_group"].astype(str) == "Sugary snacks").astype(int).to_numpy()


def hinge(y, f):
    """mean(max(0, 1 - y f))."""
    # TODO 11.1: The hinge loss, beside the logistic loss
    raise NotImplementedError("TODO 11.1")


def logistic_loss(y, f):
    """mean(log(1 + exp(-y f))), computed with np.logaddexp(0, -y f)."""
    return float(np.mean(np.logaddexp(0, -np.asarray(y) * np.asarray(f))))


def linear_svm(X, y, C):
    """make_pipeline(StandardScaler(), SVC(kernel="linear", C=C)) fitted to X, y."""
    # TODO 11.2: A linear SVM
    raise NotImplementedError("TODO 11.2")


def margin_and_support(model):
    """(2 / ||w||, the number of support vectors) of the SVC at the end of the pipeline (coef_, n_support_), in the
    standardised units."""
    # TODO 11.3: The margin and the support vectors
    raise NotImplementedError("TODO 11.3")


def rings_three_ways(seed=0):
    """Fit on mlhelp.rings(400, seed=seed), measure accuracy on mlhelp.rings(400, seed=seed + 1):
    "linear": SVC(kernel="linear"); "lifted": SVC(kernel="linear") on the three columns x1, x2, x1^2 + x2^2;
    "rbf": SVC(kernel="rbf"). A dict of the three accuracies."""
    # TODO 11.4: When no line separates: lift the data, or let a kernel do it
    raise NotImplementedError("TODO 11.4")


def rbf_grid(X, y, Cs, gammas):
    """GridSearchCV of make_pipeline(FunctionTransformer(np.log1p), StandardScaler(), SVC()) over svc__C in Cs and
    svc__gamma in gammas, cv=StratifiedKFold(5, shuffle=True, random_state=0). Return (search, table): the fitted
    search, and a DataFrame of mean_test_score with one row per C and one column per gamma."""
    # TODO 11.5: The C-gamma grid of the RBF kernel
    raise NotImplementedError("TODO 11.5")


def svr_support(X, y, epsilons):
    """A list: the number of support vectors of SVR(kernel="linear", C=10, epsilon=e) fitted to X, y, for each e.
    Points inside the tube of width e around the fit cost nothing and are not support vectors."""
    # TODO 11.6: Support vector regression: a tube of width epsilon
    raise NotImplementedError("TODO 11.6")
