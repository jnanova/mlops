"""Tests of lsq.py (Lab 2). Run: make test (or python3 test_lsq.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import mlhelp  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import lsq as S  # noqa: E402

X, y = mlhelp.linear(200, w=(2.0, -1.0, 0.5), noise=1.0, seed=0)

# 2.1
A = S.design(X)
check_eq(A.shape, (200, 4), "n rows, d + 1 columns")
check(np.all(A[:, 0] == 1) and np.allclose(A[:, 1:], X), "ones, then X")

# 2.2 and 2.3
w_ne = S.normal_equations(X, y)
w_qr = S.qr_solve(X, y)
w_np = np.linalg.lstsq(A, y, rcond=None)[0]
check(np.allclose(w_ne, w_np) and np.allclose(w_qr, w_np), "the same weights as np.linalg.lstsq")
check(np.allclose(w_ne, [3, 2, -1, 0.5], atol=0.25), "close to the true weights 3, 2, -1, 0.5")
check(np.allclose(S.design(X).T @ (y - A @ w_ne), 0, atol=1e-8), "the residual is orthogonal to every column")

# 2.4
Z, mu, sd = S.standardise(X)
check(np.allclose(Z, StandardScaler().fit_transform(X)), "as StandardScaler does it")
check(np.allclose(Z * sd + mu, X), "and it can be undone")

# 2.5
w, losses = S.gradient_descent(Z, y, lr=0.1, steps=200)
check_eq(len(losses), 200, "one loss per step")
check(all(a >= b - 1e-12 for a, b in zip(losses, losses[1:])), "the loss never rises with a small learning rate")
check(np.allclose(w, S.normal_equations(Z, y), atol=1e-6), "converges to the least-squares weights")
_, bad = S.gradient_descent(Z, y, lr=1.2, steps=30)
check(bad[-1] > bad[0], "too large a learning rate: the loss grows")

# 2.6
lin, sgd = S.sklearn_fits(X, y)
check(np.allclose(np.r_[lin.intercept_, lin.coef_], w_ne), "LinearRegression gives the same weights")
check(abs(sgd.score(X, y) - lin.score(X, y)) < 0.01, "SGD reaches almost the same R-squared")

# 2.7
xc, yc = mlhelp.curve(60, noise=0.2, seed=1)
pp = S.poly_pipeline(3).fit(xc, yc)
check_eq(list(pp.named_steps), ["poly", "scale", "lin"], "the named steps")
check_eq(list(pp["poly"].get_feature_names_out(["x"])), ["x", "x^2", "x^3"], "the features made")
check(pp.score(xc, yc) > 0.85, "a cubic follows the sine curve")
pp.set_params(poly__degree=1)
check(pp.fit(xc, yc).score(xc, yc) < 0.7, "set_params changes a step's setting: a line does not")

# 2.8
c = S.condition_numbers(np.linspace(0, 10, 50), [2, 6])
check(c[6][0] > 1e6, "raw powers of x: badly conditioned")
check(c[6][1] < c[6][0] / 100, "standardised: much better")
check(c[6][0] > c[2][0], "worse as the degree grows")
report("test_lsq")
