"""metrics.py (Lab 6): measuring a classifier. Ultra-processed (NOVA 4) or not, by two models.

Accuracy alone hides what kind of mistakes a model makes, and depends on the threshold and on how common each class
is. This lab writes the main measures from their definitions, checks them against sklearn.metrics, and compares
two models of Labs 4 and 5 on the same validation products: logistic regression and k-NN.

    frames(p)                          (X_a, y_a, X_v, y_v): fitting and validation parts of the training products
    models()                           the two models, unfitted (given)
    confusion(y, yhat)                 the 2 x 2 table [[TN, FP], [FN, TP]]
    rates(cm)                          accuracy, precision, recall, specificity, F1, balanced accuracy
    baselines(Xa, ya, Xv, yv)          the accuracy of two dummy classifiers, and the balanced accuracy of one
    roc_by_hand(y, s)                  (fpr, tpr, auc): the ROC curve at every threshold, and its area
    compare(Xa, ya, Xv, yv)            ROC AUC, average precision, Brier score and log loss of the two models
    reliability(y, prob, n_bins)       (mean predicted, fraction positive) in bins of predicted probability
    cheapest_threshold(y, prob, c_fp, c_fn)   the threshold with the lowest total cost of mistakes
"""
import os
import sys

import numpy as np
from sklearn.calibration import calibration_curve
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, balanced_accuracy_score, brier_score_loss, log_loss,
                             roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]


def frames(p):
    """Given: the training products of Lab 5, split 75 : 25 (stratified, random_state 0) into a part to fit and a
    part to validate. The locked test set is not touched."""
    d = labdata.complete(labdata.split(p)[0], FEATURES)
    d = d[d["nova_group"].notna()]
    y = (d["nova_group"] == 4).astype(int).to_numpy()
    return train_test_split(d[FEATURES], y, test_size=0.25, stratify=y, random_state=0)


def models():
    """Given: {"logistic": log1p -> scale -> LogisticRegression, "k-NN": scale -> KNeighborsClassifier(15)}."""
    return {"logistic": make_pipeline(FunctionTransformer(np.log1p), StandardScaler(),
                                      LogisticRegression(max_iter=1000)),
            "k-NN": make_pipeline(StandardScaler(), KNeighborsClassifier(15))}


def confusion(y, yhat):
    """A 2 x 2 int array: row = true class (0, 1), column = predicted class (0, 1)."""
    # TODO 6.1: The confusion matrix, counted
    raise NotImplementedError("TODO 6.1")


def rates(cm):
    """A dict with "accuracy", "precision" (TP / predicted positive), "recall" (TP / actual positive),
    "specificity" (TN / actual negative), "F1" (harmonic mean of precision and recall) and "balanced accuracy"
    (mean of recall and specificity)."""
    # TODO 6.2: Precision, recall, specificity, F1 from the four counts
    raise NotImplementedError("TODO 6.2")


def baselines(Xa, ya, Xv, yv):
    """{"most frequent": accuracy, "stratified": accuracy, "most frequent, balanced": balanced accuracy} of
    DummyClassifier(strategy="most_frequent") and DummyClassifier(strategy="stratified", random_state=0)."""
    # TODO 6.3: Baselines: what a model must beat
    raise NotImplementedError("TODO 6.3")


def roc_by_hand(y, s):
    """Sort the scores s from high to low; lowering the threshold past each distinct score adds the products with
    that score to the predicted positives. Return (fpr, tpr, auc): fpr and tpr start at 0 and end at 1, with one
    point per distinct score, and auc is the area under the curve by the trapezium rule (np.trapezoid)."""
    # TODO 6.4: The ROC curve and its area, by hand
    raise NotImplementedError("TODO 6.4")


def compare(Xa, ya, Xv, yv):
    """{name: {"ROC AUC", "average precision", "Brier", "log loss"}} for each model of models(), fitted on (Xa,
    ya), measured on (Xv, yv) with predict_proba(Xv)[:, 1]."""
    # TODO 6.5: Two models, four measures of the scores
    raise NotImplementedError("TODO 6.5")


def reliability(y, prob, n_bins=10):
    """(mean predicted probability, fraction of positives) in n_bins equal-width bins: calibration_curve with
    strategy "uniform". Note its order of results."""
    # TODO 6.6: Are the probabilities honest? A reliability table
    raise NotImplementedError("TODO 6.6")


def cheapest_threshold(y, prob, c_fp, c_fn):
    """The threshold t in np.linspace(0.01, 0.99, 99) with the lowest total cost c_fp * FP + c_fn * FN when
    predicting 1 for prob >= t (the first such t if several tie)."""
    # TODO 6.7: The threshold that a cost decides
    raise NotImplementedError("TODO 6.7")
