"""Tests of cats.py (Lab 11). Run: make test (or python3 test_cats.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import cats as C  # noqa: E402

p = labdata.load_release()
A, ya, V, yv = C.frames(p)
check_eq(len(A) + len(V), 6402, "the products of Lab 10")
check(A["brand"].nunique() > 1000 and A["group"].nunique() > 30, "many brands, some dozens of subgroups")

# 11.1
edges, codes = C.quantile_bins(A["fat"], 255)
check(len(edges) <= 254 and codes.min() >= 0 and codes.max() <= len(edges), "at most 255 bins")
x = A["fat"].to_numpy()
check(all(x[codes == k].max() <= edges[k] for k in np.unique(codes) if k < len(edges)), "each bin ends at its edge")
e2, c2 = C.quantile_bins(np.arange(10.0), 5)
check(list(c2) == [0, 0, 1, 1, 2, 2, 3, 3, 4, 4], "ten values in five bins: two in each")

# 11.2
g, h = ya.mean() - ya, np.ones(len(ya))
b, gain = C.histogram_split(codes, g, h, 1.0)
o = np.argsort(x, kind="stable")
cg, ch = np.cumsum(g[o]), np.arange(1, len(x) + 1)
cut = np.nonzero(x[o][1:] > x[o][:-1])[0]
G, H = cg[-1], len(x)
exact_gain = np.max(0.5 * (cg[cut] ** 2 / (ch[cut] + 1) + (G - cg[cut]) ** 2 / (H - ch[cut] + 1) - G ** 2 / (H + 1)))
check(gain <= exact_gain + 1e-6 and gain > 0.97 * exact_gain, "the histogram split is almost as good as the exact one")

# 11.3
s = C.speed_table(A, ya, V, yv)
check_eq(len(s), 3, "three models")
check(s.loc["LGBMRegressor", "seconds"] < s.loc["GradientBoostingRegressor (exact)", "seconds"] / 3, "LightGBM is far faster")
check(s.loc["LGBMRegressor", "R2"] > s.loc["GradientBoostingRegressor (exact)", "R2"], "and no worse")

# 11.4
lt = C.leaves_table(A, ya, V, yv, (4, 31, 511))
check(lt[31] > lt[4], "31 leaves beat 4")

# 11.5, 11.6
cat = np.array(["a", "a", "b"])
check(np.allclose(C.naive_target_mean(cat, [1.0, 3.0, 5.0]), [2, 2, 5]), "naive: a lone row gets its own answer")
o = C.ordered_statistic(cat, [1.0, 3.0, 5.0], 0.0, seed=0)
check(o[2] == 0.0 and sorted(o[:2])[0] == 0.0, "ordered: the first row of a category gets only the prior")
check(sorted(o[:2])[1] in (0.5, 1.5), "the second gets (earlier y + prior) / 2")

# 11.7
ct = C.category_table(A, ya, V, yv)
check_eq(len(ct), 5, "five models")
nv = ct.loc["brand, naive target mean"]
check(nv["train_R2"] > 0.9 and nv["R2"] < ct.loc["no categories", "R2"], "the naive mean leaks: near-perfect in training, worse on new products")
check(ct.loc["brand, ordered statistic", "R2"] > nv["R2"], "the ordered statistic does not leak")
check(ct.loc["group as a category", "R2"] > ct.loc["no categories", "R2"], "the subgroup helps")
check(ct.loc["CatBoost, brand and group", "R2"] >= ct["R2"].max() - 1e-9, "CatBoost, with both, is best")
report("test_cats")
