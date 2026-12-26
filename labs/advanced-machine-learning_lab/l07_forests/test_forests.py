"""Tests of forests.py (Lab 7). Run: make test (or python3 test_forests.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.tree import DecisionTreeClassifier  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import forests as F  # noqa: E402

# 7.1
idx, oob = F.bootstrap(10000, np.random.default_rng(0))
check_eq(len(idx), 10000, "n draws")
check(abs(len(oob) / 10000 - np.exp(-1)) < 0.01, "about 1/e = 36.8% of the rows are left out")
check(len(np.intersect1d(idx, oob)) == 0 and len(np.unique(idx)) + len(oob) == 10000, "drawn and left out: all rows once")

p = labdata.load_release()
Xa, ya, Xv, yv = F.frames(p)
check_eq(len(Xa) + len(Xv), 3818, "the products with a grade, as in Machine Learning Lab 10")

# 7.2, 7.3
trees, oobs = F.bagged_trees(Xa, ya, 30)
check(len(trees) == 30 and all(isinstance(t, DecisionTreeClassifier) for t in trees), "30 trees")
check(len({len(o) for o in oobs}) > 1, "each tree has its own out-of-bag rows")
acc1 = np.mean(trees[0].predict(np.asarray(Xv, dtype=float)) == yv)
accB = np.mean(F.vote(trees, Xv) == yv)
check(accB > acc1 + 0.03, "the vote of 30 trees beats one of them")
check_eq(list(F.vote(trees[:1], Xv[:5])), list(trees[0].predict(np.asarray(Xv[:5], dtype=float))), "one tree: its own vote")

# 7.4
o = F.oob_accuracy(trees, oobs, Xa, ya)
check(abs(o - accB) < 0.05, "out-of-bag accuracy is close to validation accuracy")

# 7.6 (uses 7.5)
t = F.max_features_table(Xa, ya, Xv, yv)
check_eq(list(t.index), [1, 2, 3, 6], "four forests")
check(t["agreement"].is_monotonic_increasing, "more features at a split: more alike trees")
check(t.loc[2, "validation"] > t.loc[6, "validation"], "two features beat all six (plain bagging)")
check(np.all(np.abs(t["oob"] - t["validation"]) < 0.04), "OOB and validation tell the same story")

# 7.7
c = F.compare(Xa, ya, Xv, yv)
check_eq(list(c.index), ["one tree", "bagging", "random forest", "extra trees"], "four models")
check(c.loc["random forest", "validation"] > c.loc["one tree", "validation"] + 0.03, "the forest beats the tree")
check(c.loc["random forest", "validation"] > 0.82, "above 82% of grades right")
report("test_forests")
