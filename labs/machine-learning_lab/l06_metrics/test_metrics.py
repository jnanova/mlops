"""Tests of metrics.py (Lab 6). Run: make test (or python3 test_metrics.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import metrics as M  # noqa: E402

p = labdata.load_release()
Xa, Xv, ya, yv = M.frames(p)
knn = M.models()["k-NN"].fit(Xa, ya)
yhat = knn.predict(Xv)
prob = knn.predict_proba(Xv)[:, 1]

# 6.1
cm = M.confusion(yv, yhat)
check(np.array_equal(cm, confusion_matrix(yv, yhat)), "as sklearn.metrics.confusion_matrix")
check_eq(int(cm.sum()), len(yv), "every product counted once")

# 6.2
r = M.rates(cm)
check(abs(r["precision"] - precision_score(yv, yhat)) < 1e-12, "precision")
check(abs(r["recall"] - recall_score(yv, yhat)) < 1e-12, "recall")
check(abs(r["F1"] - f1_score(yv, yhat)) < 1e-12, "F1")
check(abs(r["specificity"] - recall_score(yv, yhat, pos_label=0)) < 1e-12, "specificity is the recall of class 0")
check(r["recall"] > r["specificity"], "NOVA 4 is the larger class: found more often than the other")

# 6.3
b = M.baselines(Xa, ya, Xv, yv)
check(abs(b["most frequent"] - yv.mean()) < 1e-12, "always NOVA 4: accuracy = share of NOVA 4")
check_eq(b["most frequent, balanced"], 0.5, "balanced accuracy of a constant answer")
check(r["accuracy"] > b["most frequent"] + 0.1, "k-NN beats the baseline clearly")

# 6.4
toy_fpr, toy_tpr, toy_auc = M.roc_by_hand([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8])
check(np.allclose(toy_fpr, [0, 0, 0.5, 0.5, 1]) and np.allclose(toy_tpr, [0, 0.5, 0.5, 1, 1]), "the classic toy")
check(abs(toy_auc - 0.75) < 1e-12, "its area is 0.75")
fpr, tpr, auc = M.roc_by_hand(yv, prob)
check(abs(auc - roc_auc_score(yv, prob)) < 1e-9, "the same area as roc_auc_score, with tied scores")
check_eq(len(fpr), len(np.unique(prob)) + 1, "one point per distinct score, and (0, 0)")

# 6.5
c = M.compare(Xa, ya, Xv, yv)
check_eq(sorted(c), ["k-NN", "logistic"], "two models")
check(c["k-NN"]["ROC AUC"] > c["logistic"]["ROC AUC"] + 0.03, "k-NN ranks the products better")
check(all(c[m]["average precision"] > yv.mean() for m in c), "average precision above the share of positives")
check(all(0 < c[m]["Brier"] < 0.25 for m in c), "Brier scores below 0.25 (what always saying 0.5 gives)")

# 6.6
mean, frac = M.reliability(yv, prob, 10)
check(len(mean) == len(frac) and len(mean) >= 8, "one point per non-empty bin")
check(np.all(np.diff(mean) > 0), "mean predicted probability rises from bin to bin")
check(np.max(np.abs(mean - frac)) < 0.2, "k-NN's probabilities are roughly honest here")

# 6.7
t1 = M.cheapest_threshold(yv, prob, c_fp=1, c_fn=1)
t2 = M.cheapest_threshold(yv, prob, c_fp=5, c_fn=1)
check(0.3 <= t1 <= 0.7, "equal costs: a threshold near the middle")
check(t2 > t1, "costly false alarms: a higher threshold")
report("test_metrics")
