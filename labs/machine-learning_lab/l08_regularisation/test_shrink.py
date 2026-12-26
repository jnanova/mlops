"""Tests of shrink.py (Lab 8). Run: make test (or python3 test_shrink.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.linear_model import Lasso, Ridge  # noqa: E402
from sklearn.preprocessing import PolynomialFeatures, StandardScaler  # noqa: E402

import labdata  # noqa: E402
import mlhelp  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import shrink as S  # noqa: E402

p = labdata.load_release()
small, valid = S.frames(p, 200)
check_eq((len(small), len(valid)), (200, 6202), "200 products to fit, 6,202 to validate")
Z = StandardScaler().fit_transform(PolynomialFeatures(3, include_bias=False).fit_transform(small[S.FEATURES]))
y = small["saturated_fat"].to_numpy()
check_eq(Z.shape, (200, 83), "83 features")

# 8.1
X, yl = mlhelp.linear(100, w=(2.0, -1.0, 0.5), seed=3)
b, w = S.ridge_closed_form(X, yl, 10.0)
r = Ridge(alpha=10.0).fit(X, yl)
check(np.allclose(w, r.coef_) and abs(b - r.intercept_) < 1e-9, "the same as Ridge(alpha=10)")
check(np.allclose(S.ridge_closed_form(X, yl, 0.0)[1], np.linalg.lstsq(X - X.mean(0), yl - yl.mean(), rcond=None)[0]),
      "lam = 0 is least squares")

# 8.2
alphas = np.logspace(-2, 4, 7)
path = S.ridge_path(Z, y, alphas)
check_eq(path.shape, (7, 83), "one row per alpha")
norms = np.linalg.norm(path, axis=1)
check(np.all(np.diff(norms) < 0), "the length of w falls as alpha grows")
check(np.count_nonzero(path[-1]) == 83, "but no weight becomes exactly zero")

# 8.3
check(np.allclose(S.soft_threshold([-3, -0.5, 0, 0.5, 3], 1), [-2, 0, 0, 0, 2]), "shrink by 1, zero inside [-1, 1]")
Q = np.linalg.qr(np.random.default_rng(0).normal(size=(100, 4)))[0] * 10      # columns with Q^T Q / n = I
yq = Q @ [3.0, -2.0, 0.5, 0.1] + np.random.default_rng(1).normal(0, 0.1, 100)
las = Lasso(alpha=0.6, fit_intercept=False, tol=1e-10, max_iter=100000).fit(Q, yq)
check(np.allclose(las.coef_, S.soft_threshold(Q.T @ yq / 100, 0.6), atol=1e-6),
      "for orthonormal columns the lasso is the soft-thresholded least-squares solution")

# 8.4
counts = S.lasso_counts(Z, y, [0.001, 0.01, 0.1, 1, 10])
check(all(a >= b for a, b in zip(counts, counts[1:])), "fewer weights as alpha grows")
check(counts[-1] == 0 and counts[2] < 30, "a large alpha keeps none; a moderate one keeps a few")

# 8.5
c = S.compare_small(small, valid, 3)
check(c["least squares"] > 20, "least squares on 83 features and 200 products: far off on new products")
check(c["ridge"] < 7 and c["lasso"] < 7, "ridge and lasso: about 6 g, as good as a model fitted on all products")
check(c["lasso non-zero"] < 40, "the lasso keeps fewer than half of the features")

# 8.6
e = S.elastic_counts(Z, y, 0.1, [0.01, 0.5, 1.0])
check(e[0] > e[2], "more of the ridge penalty: more weights kept")

# 8.7
G = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]
d = labdata.complete(labdata.split(p)[0], G)
d = d[d["nova_group"].notna()]
P = PolynomialFeatures(2, include_bias=False).fit_transform(np.log1p(d[G]))
n = S.logistic_l1_counts(P, (d["nova_group"] == 4).astype(int), [0.001, 0.01, 0.1, 1])
check(all(a <= b for a, b in zip(n, n[1:])), "larger C (weaker penalty): more coefficients")
check(n[0] <= 3 and n[-1] >= 25, "from almost none to almost all of the 35")
report("test_shrink")
