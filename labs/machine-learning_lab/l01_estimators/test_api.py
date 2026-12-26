"""Tests of api.py (Lab 1). Run: make test (or python3 test_api.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.exceptions import NotFittedError  # noqa: E402
from sklearn.linear_model import LinearRegression  # noqa: E402

from labtest import check, check_eq, raises, report  # noqa: E402
import api as A  # noqa: E402

# 1.1
Xtr, Xte, ytr, yte = A.make_split(20, seed=0)
check_eq((Xtr.shape, Xte.shape), ((15, 1), (5, 1)), "the shapes of the two parts")
check_eq(ytr.shape, (15,), "y is one-dimensional")
check(np.all((Xtr >= 0) & (Xtr <= 1)), "x in [0, 1]")
check(np.allclose(A.make_split(20, seed=0)[0], Xtr), "the same split every time")

# 1.2
m = A.fit_line(Xtr, ytr)
check(isinstance(m, LinearRegression), "a LinearRegression")
check_eq(m.coef_.shape, (1,), "one coefficient for one column")
check(m.coef_[0] < 0, "sin(2 pi x) falls over [0, 1] on the whole: a negative slope")
check(abs(m.score(Xtr, ytr) - 1 + np.mean((ytr - m.predict(Xtr)) ** 2) / np.var(ytr)) < 1e-9, "score is R-squared")

# 1.3 and 1.4
mr = A.MeanRegressor()
raises(NotFittedError, mr.predict, Xte)
check(mr.fit(Xtr, ytr) is mr, "fit returns the estimator itself")
check(abs(mr.mean_ - ytr.mean()) < 1e-12, "mean_ is the mean of the training targets")
check_eq(mr.predict(Xte).shape, (5,), "one prediction per row")
check(abs(mr.score(Xtr, ytr)) < 1e-12, "R-squared of the mean on the training part is 0")
check(mr.score(Xte, yte) <= 0.05, "and on the test part not better than about 0")
check_eq(sorted(mr.get_params()), [], "no settings")

# 1.5
e = A.errors_by_degree(Xtr, ytr, Xte, yte, [1, 3, 9])
check_eq(list(e.columns), ["train", "test"], "the columns")
check_eq(list(e.index), [1, 3, 9], "one row per degree")
check(e["train"].is_monotonic_decreasing, "training error falls as the degree grows")
check(e.loc[3, "test"] < e.loc[1, "test"], "degree 3 beats a line on new data")
check(e.loc[3, "test"] < 0.45, "degree 3 is close to the noise level (0.3)")
check(e.loc[9, "train"] < e.loc[3, "train"], "degree 9 fits the training points more closely")
check(e.loc[9, "test"] > 2 * e.loc[3, "test"], "but does much worse on new data: overfitting")

# 1.6
big = A.poly_model(5).fit(Xtr, ytr)
c = A.fresh_copy(big)
check(c is not big, "a new object")
check_eq(c.get_params()["polynomialfeatures__degree"], 5, "the same settings")
check(not hasattr(c[-1], "coef_"), "nothing learnt")
report("test_api")
