"""Tests of curves.py (Lab 7). Run: make test (or python3 test_curves.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from sklearn.linear_model import LinearRegression  # noqa: E402
from sklearn.neighbors import KNeighborsRegressor  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import curves as C  # noqa: E402

# 7.1 and 7.2
b1, b3 = C.bias_variance(1, 100), C.bias_variance(3, 100)
check_eq(sorted(b1), ["bias2", "variance"], "two numbers")
check(b1["bias2"] > 10 * b3["bias2"], "a straight line: large bias")
t = C.bv_table([1, 3, 5, 9], n_sets=100)
check_eq(list(t.columns), ["bias2", "variance", "total"], "the columns")
check(t.loc[3, "variance"] < t.loc[5, "variance"] < t.loc[9, "variance"] / 10, "variance grows with the degree")
check(t["total"].idxmin() == 3, "the best degree is 3")
check(abs(t.loc[1, "total"] - t.loc[1, "bias2"] - t.loc[1, "variance"]) < 1e-12, "total = bias2 + variance")

# 7.3 and 7.4: saturated fat from five nutrients, on the training products
cols = ["fat", "carbohydrates", "sugars", "protein", "salt"]
d = labdata.complete(labdata.split(labdata.load_release())[0], cols + ["saturated_fat"]).sample(3000, random_state=0)
X, y = d[cols], d["saturated_fat"]
lin = C.learning(LinearRegression(), X, y, [0.1, 0.4, 1.0])
check_eq(list(lin.columns), ["size", "train", "valid"], "the columns")
check_eq(list(lin["size"]), [240, 960, 2400], "sizes as fractions of the 2,400 rows of a training fold")
check(abs(lin["train"].iloc[-1] - lin["valid"].iloc[-1]) < 1.0, "a linear model: the curves meet (bias)")
knn = make_pipeline(StandardScaler(), KNeighborsRegressor(1))
one = C.learning(knn, X, y, [0.1, 1.0])
check(one["valid"].iloc[-1] > 1.4 * one["train"].iloc[-1], "1-NN: a wide gap between training and validation error")
check(one["train"].iloc[-1] > 1, "not zero training error: some products share all five values but not saturated fat")
v = C.validation(make_pipeline(StandardScaler(), KNeighborsRegressor()), X, y, "kneighborsregressor__n_neighbors",
                 [1, 5, 15, 50, 200])
check(v["train"].is_monotonic_increasing, "more neighbours: smoother, more training error")
check(v["valid"].idxmin() in (1, 2), "the validation error is least at 5 or 15")

# 7.5
check_eq(C.diagnose(0.1, 6.0, 4.0), "high variance", "a big gap")
check_eq(C.diagnose(6.0, 6.2, 4.0), "high bias", "no gap, but too much error")
check_eq(C.diagnose(3.8, 3.9, 4.0), "good enough", "small and close")
report("test_curves")
