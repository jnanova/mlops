"""Tests of svm.py (Lab 11). Run: make test (or python3 test_svm.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import svm as S  # noqa: E402

p = labdata.load_release()
X, y = S.snack_frames(p)
check_eq(len(X), 1200, "1,200 sweet and salty snacks")

# 11.1
yy, f = np.array([1, 1, -1, -1]), np.array([2.0, 0.5, -3.0, 0.2])
check(abs(S.hinge(yy, f) - (0 + 0.5 + 0 + 1.2) / 4) < 1e-12, "hinge: zero beyond the margin, linear inside")
check(S.logistic_loss(yy, f) > 0 and S.logistic_loss([1], [5.0]) > 0, "the logistic loss is never exactly zero")

# 11.2 and 11.3
m1, m100 = S.linear_svm(X, y, 0.01), S.linear_svm(X, y, 1.0)
check(m100.score(X, y) > 0.88, "a straight line separates most sweet from salty snacks")
w1, n1 = S.margin_and_support(m1)
w100, n100 = S.margin_and_support(m100)
check(w1 > w100 and n1 > n100, "small C: a wide margin with many support vectors; large C: narrow, few")
sv = m100[-1].support_
check(((2 * y[sv] - 1) * m100.decision_function(X.iloc[sv])).max() <= 1 + 1e-3,
      "every support vector has y f(x) <= 1: on the margin, inside it, or on the wrong side")

# 11.4
r = S.rings_three_ways()
check(r["linear"] < 0.7, "a line cannot separate two rings")
check(r["lifted"] > 0.95 and r["rbf"] > 0.95, "a third coordinate, or the RBF kernel, can")

# 11.5
G = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]
d = labdata.complete(labdata.split(p)[0], G)
d = d[d["nova_group"].notna()]
gs, table = S.rbf_grid(d[G], (d["nova_group"] == 4).astype(int), [0.1, 1, 10], [0.01, 0.1, 1, 10])
check_eq(table.shape, (3, 4), "3 values of C, 4 of gamma")
check(table.values.max() > 0.82, "the best cell above 0.82")
check(table.loc[10, 1] > table.loc[10, 0.01] and table.loc[10, 1] > table.loc[10, 10] - 0.0,
      "gamma too small (too smooth) or too large (too local) both do worse")

# 11.6
e = labdata.complete(labdata.split(p)[0], ["fat", "carbohydrates", "protein"]).sample(800, random_state=0)
n = S.svr_support(e[["fat", "carbohydrates", "protein"]], e["energy_kcal"], [1, 10, 40])
check(n[0] > n[1] > n[2], "a wider tube: fewer support vectors")
report("test_svm")
