"""Tests of gb.py (Lab 9). Run: make test (or python3 test_gb.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import gb  # noqa: E402

# 9.1, 9.2 on a toy: one tree of depth 1, learning rate 1
X = np.array([[0.0], [1.0], [2.0], [3.0]])
y = np.array([1.0, 1.0, 5.0, 5.0])
f0, trees = gb.gb_fit(X, y, 1, 1.0, 1)
check(f0 == 3.0 and np.allclose(gb.gb_predict(f0, trees, 1.0, X), y), "one stump on the residuals fixes a step exactly")
f0, trees = gb.gb_fit(X, y, 2, 0.5, 1)
check(np.allclose(gb.gb_predict(f0, trees, 0.5, X), [1.5, 1.5, 4.5, 4.5]), "two half steps: 3/4 of the way")

p = labdata.load_release()
Xa, ya, Xv, yv = gb.frames(p)
check_eq(len(Xa) + len(Xv), 6402, "products with saturated fat and the six nutrients")
f0, trees = gb.gb_fit(Xa, ya, 100, 0.1)
check(abs(f0 - ya.mean()) < 1e-12 and len(trees) == 100, "start at the mean; 100 trees")
mine = gb.gb_predict(f0, trees, 0.1, Xv)
sk = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=0).fit(Xa, ya)
r2 = 1 - np.sum((yv - mine) ** 2) / np.sum((yv - yv.mean()) ** 2)
check(abs(r2 - sk.score(Xv, yv)) < 0.03, "the same quality as GradientBoostingRegressor")
check(np.corrcoef(mine, sk.predict(Xv))[0, 1] > 0.98, "and almost the same predictions")

# 9.3
s = gb.staged_r2(f0, trees, 0.1, Xv, yv)
check_eq(len(s), 100, "one R squared per tree")
check(abs(s[-1] - r2) < 1e-9 and s[0] < 0.2 and s.max() > 0.6, "from almost nothing to above 0.6")
st = gb.staged_r2(f0, trees, 0.1, Xa, ya)
check(np.all(np.diff(st) > -1e-12), "on the training rows, R squared never falls")

# 9.4
t = gb.lr_table(Xa, ya, Xv, yv, lrs=(1.0, 0.1), M=300)
check_eq(list(t.index), [1.0, 0.1], "two learning rates")
check(t.loc[0.1, "best_trees"] > t.loc[1.0, "best_trees"], "a smaller step needs more trees")
check(t.loc[0.1, "best_r2"] > t.loc[1.0, "best_r2"] + 0.02, "and does better")

# 9.5
f0a, ta = gb.gb_fit_absolute(Xa, ya, 200, 0.1)
check(f0a == np.median(ya), "start at the median")
pa = gb.gb_predict(f0a, ta, 0.1, Xv)
sa = GradientBoostingRegressor(loss="absolute_error", n_estimators=200, random_state=0).fit(Xa, ya)
check(abs(np.median(np.abs(pa - yv)) - np.median(np.abs(sa.predict(Xv) - yv))) < 0.1, "like loss='absolute_error'")
f0s, ts = gb.gb_fit(Xa, ya, 200, 0.1)
ps = gb.gb_predict(f0s, ts, 0.1, Xv)
check(np.median(np.abs(pa - yv)) < np.median(np.abs(ps - yv)), "a smaller typical error than the squared loss")

# 9.6
yb, ybv = (ya > 5).astype(int), (yv > 5).astype(int)
f0l, tl = gb.gb_fit_logistic(Xa, yb, 100, 0.1)
check(abs(1 / (1 + np.exp(-f0l)) - yb.mean()) < 1e-12, "start at the log-odds of the share")
pl = 1 / (1 + np.exp(-gb.gb_predict(f0l, tl, 0.1, Xv)))
sc = GradientBoostingClassifier(n_estimators=100, random_state=0).fit(Xa, yb)
check(np.abs(pl - sc.predict_proba(Xv)[:, 1]).mean() < 0.01, "the same probabilities as GradientBoostingClassifier")
check(roc_auc_score(ybv, pl) > 0.9, "more than 5 g of saturated fat: AUC above 0.9")
report("test_gb")
