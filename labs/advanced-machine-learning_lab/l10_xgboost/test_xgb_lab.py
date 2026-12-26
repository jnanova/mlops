"""Tests of xgb_lab.py (Lab 10). Run: make test (or python3 test_xgb_lab.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import xgboost as xgb  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import xgb_lab as X  # noqa: E402

# 10.1
g, h = X.grad_hess([1.0, 2.0], [0.5, 3.0])
check(np.allclose(g, [-0.5, 1.0]) and np.allclose(h, 1), "squared loss: g = F - y, h = 1")
g, h = X.grad_hess([1, 0], [0.0, 0.0], "logistic")
check(np.allclose(g, [-0.5, 0.5]) and np.allclose(h, 0.25), "log loss at log-odds 0: g = p - y, h = 1/4")

# 10.2, 10.3
check(X.leaf_weight(-10.0, 4.0, 1.0) == 2.0, "w = -G / (H + lambda)")
check(abs(X.split_gain(-4.0, 2.0, 4.0, 2.0, 0.0) - 8.0) < 1e-12, "a clean split of two pairs: gain 8")
check(abs(X.split_gain(-4.0, 2.0, 4.0, 2.0, 0.0, 9.0) + 1.0) < 1e-12, "gamma 9: the split is not worth it")
check(X.split_gain(-4.0, 2.0, 4.0, 2.0, 10.0) < X.split_gain(-4.0, 2.0, 4.0, 2.0, 0.0), "lambda lowers the gain")

# 10.4 against a one-split XGBoost tree
p = labdata.load_release()
Xa, ya, Xv, yv = X.frames(p)
check_eq(len(Xa) + len(Xv), 6402, "the products of Lab 9")
check(Xa["fibre"].isna().mean() > 0.2, "fibre is missing for many")
base = float(ya.mean())
g, h = X.grad_hess(ya, np.full(len(ya), base))
t, gain, wl, wr = X.best_split(Xa["fat"], g, h, 1.0)
m = xgb.XGBRegressor(n_estimators=1, max_depth=1, learning_rate=1.0, reg_lambda=1.0, base_score=base,
                     tree_method="exact").fit(Xa[["fat"]], ya)
tab = m.get_booster().trees_to_dataframe()
check(abs(tab.loc[0, "Split"] - t) < 1e-3, "the same threshold as XGBoost")
check(abs(tab.loc[0, "Gain"] - 2 * gain) / tab.loc[0, "Gain"] < 1e-4, "the same gain (XGBoost prints it without the 1/2)")
check(np.allclose(tab.loc[1:2, "Gain"].to_numpy(), [wl, wr], atol=1e-4), "the same leaf weights")

# 10.5
es = X.early_stopped(Xa, ya)
check(50 < es.best_iteration < 2900, "it stopped well before 3,000 trees")
check(es.score(Xv, yv) > 0.6, "validation R squared above 0.6")

# 10.6
mt = X.missing_table(Xa, ya, Xv, yv)
check_eq(list(mt.index), ["left missing", "filled with the median", "filled with 0", "fibre dropped"], "four versions")
check(mt.loc["left missing", "R2"] >= mt["R2"].max() - 1e-9, "leaving it missing is best")

# 10.7
pt = X.penalty_table(Xa, ya, Xv, yv, [(0.0, 0.0), (100.0, 0.0), (1.0, 0.0), (1.0, 100.0)])
check_eq(list(pt.index.names), ["reg_lambda", "gamma"], "indexed by the two penalties")
check(pt.loc[(100.0, 0.0), "mean_leaf"] < pt.loc[(0.0, 0.0), "mean_leaf"] / 3, "lambda shrinks the leaf weights")
check(pt.loc[(1.0, 100.0), "leaves"] < pt.loc[(1.0, 0.0), "leaves"] / 4, "gamma removes most splits")
check(pt.loc[(1.0, 100.0), "R2"] > pt.loc[(0.0, 0.0), "R2"], "and both help here")
report("test_xgb_lab")
