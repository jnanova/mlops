"""Tests of trees.py (Lab 10). Run: make test (or python3 test_trees.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from sklearn.tree import DecisionTreeClassifier, export_text  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import trees as T  # noqa: E402

p = labdata.load_release()
Xa, ya, Xv, yv = T.frames(p)
check_eq(len(Xa) + len(Xv), 3818, "the training products with a grade")
check(Xa["fibre"].isna().mean() > 0.3, "fibre is missing for many: the tree must cope")

# 10.1
check_eq(T.gini(["a", "a", "a"]), 0.0, "a pure set")
check(abs(T.gini(["a", "b"]) - 0.5) < 1e-12 and abs(T.entropy(["a", "b"]) - 1) < 1e-12, "two classes, half each")
check(abs(T.gini(list("aabbcc")) - 2 / 3) < 1e-12, "three classes, a third each")

# 10.2
t, d = T.best_split([1, 2, 3, 10, 11, 12], list("aaabbb"))
check(t == 6.5 and abs(d - 0.5) < 1e-12, "a toy split: halfway between 3 and 10, all impurity gone")
t, d = T.best_split(Xa["saturated_fat"], ya)
stump = DecisionTreeClassifier(max_depth=1).fit(Xa[["saturated_fat"]], ya)
check(abs(t - stump.tree_.threshold[0]) < 1e-5, "the same threshold as a tree of depth 1 (which stores it in 32 bits)")

# 10.3
acc = {k: T.grade_tree(Xa, ya, k).score(Xv, yv) for k in (1, 3, 6, 10)}
check(acc[3] > acc[1] + 0.1 and acc[6] > acc[3], "deeper trees, better grades, up to a point")
check(acc[6] > 0.7, "depth 6: above 70% of grades right")
rules = export_text(T.grade_tree(Xa, ya, 3), feature_names=T.FEATURES)
check(rules.count("class:") == 8, "depth 3: eight leaves, eight rules")

# 10.4
full = DecisionTreeClassifier(random_state=0).fit(Xa, ya)
pr = T.pruned_tree(Xa, ya)
check(pr.get_n_leaves() < full.get_n_leaves() / 3, "pruning removes most of the leaves")
check(pr.score(Xv, yv) >= full.score(Xv, yv) - 0.01, "and loses nothing on new products")

# 10.5
Xs, ys, Xsv, ysv = T.frames(p, "score")
r2 = T.score_r2_by_depth(Xs, ys, Xsv, ysv, [2, 4, 8])
check(r2.is_monotonic_increasing and r2[8] > 0.8, "the points: R-squared above 0.8 at depth 8")

# 10.6
imp = T.importances(T.grade_tree(Xa, ya, 6), Xv, yv)
check_eq(sorted(imp.columns), ["impurity", "permutation"], "two columns")
check(abs(imp["impurity"].sum() - 1) < 1e-9, "impurity importances sum to 1")
check(set(imp.index[:3]) & {"saturated_fat", "sugars", "salt", "energy_kcal"} != set(), "a Nutri-Score nutrient on top")
check(imp.loc["fibre", "impurity"] > 0, "fibre is used, missing values and all")
report("test_trees")
