"""Tests of ada.py (Lab 8). Run: make test (or python3 test_ada.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.ensemble import AdaBoostClassifier  # noqa: E402
from sklearn.tree import DecisionTreeClassifier  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import ada  # noqa: E402

# 8.1
x = np.array([1.0, 2, 3, 4, 5, 6])
y = np.array([-1, -1, -1, 1, 1, 1])
t, s, e = ada.stump_fit(x, y, np.full(6, 1 / 6))
check(t == 3.5 and s == 1 and abs(e) < 1e-12, "a clean split between 3 and 4")
t, s, e = ada.stump_fit(x, -y, np.full(6, 1 / 6))
check(t == 3.5 and s == -1 and abs(e) < 1e-12, "the other sign")
w = np.array([0.05, 0.05, 0.05, 0.05, 0.05, 0.75])
t, s, e = ada.stump_fit(x, np.array([1, 1, 1, 1, 1, -1]), w)
check(t == 5.5 and abs(e) < 1e-12, "heavy weight on one row moves the split to it")

p = labdata.load_release()
Xa, ya, Xv, yv = ada.frames(p)
check(set(ya) == {-1, 1} and 0.4 < np.mean(ya == 1) < 0.7, "labels -1 and +1")

# 8.2, 8.3
stumps, alphas, errs = ada.adaboost(Xa, ya, 100)
check_eq(len(stumps), 100, "100 stumps")
check(errs[0] < 0.3 and all(0 < e < 0.5 for e in errs), "every stump is better than a coin, under its weights")
check(np.all(np.array(alphas) > 0), "every stump gets a positive vote")
acc1 = np.mean(stumps[0].predict(Xv) == yv)
acc = np.mean(ada.adaboost_predict(stumps, alphas, Xv) == yv)
check(acc > acc1 + 0.08, "100 stumps beat one by far")
five = ada.FEATURES[:5]                     # AdaBoostClassifier does not accept missing values: fibre left out
s5, a5, _ = ada.adaboost(Xa[five], ya, 100)
sk = AdaBoostClassifier(DecisionTreeClassifier(max_depth=1, random_state=0), n_estimators=100, random_state=0)
sk.fit(Xa[five], ya)
check(np.mean(sk.predict(Xv[five]) == ada.adaboost_predict(s5, a5, Xv[five])) > 0.99, "the same vote as AdaBoostClassifier")

# 8.4
ea, ev = ada.staged_errors(stumps, alphas, Xa, ya, Xv, yv)
check_eq(len(ea), 100, "one number per round")
check(abs(ev[-1] - (1 - acc)) < 1e-12, "the last stage is the full vote")
check(ea[-1] < ea[0] - 0.1, "the training error falls")
bound = np.cumprod([2 * np.sqrt(e * (1 - e)) for e in errs])
check(np.all(ea <= bound + 1e-12), "and stays below the bound: the product of 2 sqrt(err (1 - err))")

# 8.5
fw = ada.flipped_weight(Xa, ya, 100, 0.1)
check(fw > 0.25, "10% of the labels flipped, but far more than 10% of the weight on them")
report("test_ada")
