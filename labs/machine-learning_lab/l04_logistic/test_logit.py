"""Tests of logit.py (Lab 4). Run: make test (or python3 test_logit.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from scipy.special import expit, softmax  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import accuracy_score, log_loss  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import logit as G  # noqa: E402

p = labdata.load_release()
Xtr, ytr, Xte, yte = G.frames(p)
check_eq((len(Xtr), len(Xte)), (3818, 981), "the products with a grade and the five features")

# 4.1
z = np.array([-1000.0, -5, 0, 5, 1000])
with np.errstate(over="raise"):
    s = G.sigmoid(z)
check(np.allclose(s, expit(z)), "as scipy.special.expit, with no overflow")

# 4.2
y = np.array([1, 0, 1, 1])
pr = np.array([0.9, 0.2, 0.6, 1.0])
check(abs(G.cross_entropy(y, pr) - log_loss(y, pr)) < 1e-9, "as sklearn.metrics.log_loss")
check(G.cross_entropy([1], [0.0]) < 40, "a probability of 0 for the true class: large, but finite")

# 4.3 and 4.4
Z = StandardScaler().fit_transform(np.log1p(Xtr))
w = G.fit_by_gradient(Z, ytr)
ref = LogisticRegression(C=1e6, max_iter=5000).fit(Z, ytr)
check(np.allclose(w, np.r_[ref.intercept_, ref.coef_[0]], atol=0.05), "gradient descent finds the unpenalised fit")
m = G.fit_logistic(Xtr, ytr)
check(accuracy_score(yte, m.predict(Xte)) > 0.85, "above 85% correct on the test set")
check(np.allclose(expit(m.decision_function(Xte)), m.predict_proba(Xte)[:, 1]),
      "decision_function is the log-odds: its sigmoid is the probability")

# 4.5
o = G.odds_ratios(m, G.FEATURES)
check_eq(sorted(o.index), sorted(G.FEATURES), "one odds ratio per feature")
check(o["saturated_fat"] > 1 and o["sugars"] > 1 and o["salt"] > 1, "more saturated fat, sugar, salt: higher odds")
check(o["protein"] < 1, "more protein: lower odds")
check(o.is_monotonic_decreasing, "largest first")

# 4.6
check(np.array_equal(G.predict_at(m, Xte, 0.5), m.predict(Xte)), "t = 0.5 is what predict does")
check(G.predict_at(m, Xte, 0.8).sum() < G.predict_at(m, Xte, 0.5).sum(), "a higher threshold: fewer positives")

# 4.7
Xtr5, gtr, Xte5, gte = G.frames(p, target="grade")
g = G.grade_model(Xtr5, gtr)
check_eq(list(g.classes_), ["a", "b", "c", "d", "e"], "five classes")
P = g.predict_proba(Xte5)
check(np.allclose(P.sum(axis=1), 1), "probabilities sum to 1")
check(np.allclose(P, softmax(g.decision_function(Xte5), axis=1)), "they are the softmax of the scores")
check(accuracy_score(gte, g.predict(Xte5)) > 0.6, "above 60% of grades right")
report("test_logit")
