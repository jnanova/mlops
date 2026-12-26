"""logit.py (Lab 4): logistic regression. Which products get a Nutri-Score of D or E?

The Nutri-Score grade (a best to e worst) is computed from energy, saturated fat, sugars, salt, fibre, protein and
the share of fruit and vegetables. Here a logistic model learns "D or E" from five of these, and then all five
grades. The data are the products of the training part whose grade and five nutrients are given.

    FEATURES                       energy_kcal, saturated_fat, sugars, salt, protein
    frames(p)                      (X_train, y_train, X_test, y_test) for "grade D or E" (given)
    sigmoid(z)                     1 / (1 + exp(-z)), without overflow for large |z|
    cross_entropy(y, prob)         the mean log loss of probabilities prob for labels y in {0, 1}
    fit_by_gradient(Z, y, lr, steps)   [b, w1, ...] by gradient descent on the cross-entropy (Z standardised)
    fit_logistic(X, y)             log1p -> StandardScaler -> LogisticRegression, fitted
    odds_ratios(model, names)      exp(coefficient): the factor on the odds per standard deviation (of log(1 + x))
    predict_at(model, X, t)        1 where the probability of class 1 is at least t
    grade_model(X, grades)         the same pipeline for the five grades a to e (softmax)
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["energy_kcal", "saturated_fat", "sugars", "salt", "protein"]


def frames(p, target="de"):
    """Given: the products with a grade and the five features, split by the locked test set. target "de": y is 1 for
    grades d and e; target "grade": y is the grade itself (a to e, as text)."""
    train, test = labdata.split(labdata.complete(p[p["nutriscore_grade"].notna()], FEATURES))
    def y(df):
        g = df["nutriscore_grade"].astype(str)
        return g.isin(["d", "e"]).astype(int).to_numpy() if target == "de" else g.to_numpy()
    return train[FEATURES], y(train), test[FEATURES], y(test)


def sigmoid(z):
    """The logistic function of an array z. For z < 0 write it as exp(z) / (1 + exp(z)), so that exp never
    overflows."""
    # TODO 4.1: The sigmoid, safe for large |z|
    raise NotImplementedError("TODO 4.1")


def cross_entropy(y, prob):
    """mean(-(y log p + (1 - y) log(1 - p))), with p clipped to [1e-15, 1 - 1e-15]."""
    # TODO 4.2: The cross-entropy (log loss)
    raise NotImplementedError("TODO 4.2")


def fit_by_gradient(Z, y, lr=0.5, steps=2000):
    """Weights [b, w1, ..., wd] of the logistic model by batch gradient descent from 0 on the mean cross-entropy:
    with A = [1 | Z] and p = sigmoid(A w), the gradient is A^T (p - y) / n."""
    # TODO 4.3: Logistic regression by gradient descent
    raise NotImplementedError("TODO 4.3")


def fit_logistic(X, y):
    """make_pipeline(FunctionTransformer(np.log1p), StandardScaler(), LogisticRegression(max_iter=1000)), fitted.
    The nutrients are skewed (a few products have 20 times the typical salt), so each is first replaced by
    log(1 + value); Lab 12 returns to such transformations."""
    # TODO 4.4: The same model in scikit-learn
    raise NotImplementedError("TODO 4.4")


def odds_ratios(model, names):
    """A Series, index names, of exp(coef_) of the pipeline's last step: how many times the odds of D or E grow
    when log(1 + feature) rises by one standard deviation, the others held fixed. Sorted, largest first."""
    # TODO 4.5: Reading the coefficients as odds ratios
    raise NotImplementedError("TODO 4.5")


def predict_at(model, X, t):
    """1 where predict_proba(X)[:, 1] >= t, else 0 (an int array)."""
    # TODO 4.6: A threshold of your choice
    raise NotImplementedError("TODO 4.6")


def grade_model(X, grades):
    """The pipeline of fit_logistic, with LogisticRegression(max_iter=2000), fitted to the five grades: with more
    than two classes the lbfgs solver fits the multinomial (softmax) model."""
    # TODO 4.7: Five classes: the softmax model
    raise NotImplementedError("TODO 4.7")
