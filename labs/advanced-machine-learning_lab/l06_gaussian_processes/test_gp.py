"""Tests of gp.py (Lab 6). Run: make test (or python3 test_gp.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.gaussian_process import GaussianProcessRegressor  # noqa: E402
from sklearn.gaussian_process.kernels import RBF, WhiteKernel  # noqa: E402

import labdata  # noqa: E402
import mlhelp  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import gp  # noqa: E402

x, y = mlhelp.curve(20, 0.3, seed=0)
grid = np.linspace(0, 1, 101).reshape(-1, 1)

# 6.1
m, s = gp.gp_predict(x, y, grid, 0.1, 1.0, 0.3)
sk = GaussianProcessRegressor(1.0 ** 2 * RBF(0.1) + WhiteKernel(0.09), optimizer=None).fit(x, y)
ms, ss = sk.predict(grid, return_std=True)
check(np.allclose(m, ms, atol=1e-8), "the same mean as GaussianProcessRegressor with fixed settings")
check(np.allclose(s ** 2 + 0.09, ss ** 2, atol=1e-8), "scikit-learn's sd includes the noise: sd^2 + noise^2")
far = gp.gp_predict(x, y, np.array([[3.0]]), 0.1, 1.0, 0.3)
check(abs(far[0][0]) < 1e-6 and abs(far[1][0] - 1.0) < 1e-6, "far from the data: the prior (mean 0, sd = scale)")

# 6.2, 6.3
check(abs(gp.log_marginal(x, y, 0.1, 1.0, 0.3) - sk.log_marginal_likelihood_value_) < 1e-6,
      "the same marginal likelihood as scikit-learn")
lengths = np.array([0.01, 0.03, 0.1, 0.2, 0.5, 1.0])
lm = [gp.log_marginal(x, y, ell, 1.0, 0.3) for ell in lengths]
check(np.argmax(lm) not in (0, 5), "too short and too long are both worse")
check_eq(gp.best_length(x, y, lengths, 1.0, 0.3), 0.2, "the best of the grid is 0.2")

# 6.4, 6.5
p = labdata.load_release()
Xa, ya, Xv, yv = gp.frames_biscuits(p)
check_eq(len(Xa) + len(Xv), 606, "biscuits and cakes with saturated fat")
g = gp.fit_gpr(Xa, ya)
params = g.kernel_.get_params()
check(5 < params["k1__k2__length_scale"] < 100, "a length scale of some grams of fat")
mv, sv = g.predict(Xv, return_std=True)
check(g.score(Xv, yv) > 0.35, "fat explains part of saturated fat")
cov = gp.coverage(yv, mv, sv)
check(0.85 < cov < 0.99, "95% intervals hold about 95% of the new products")
check_eq(gp.coverage([0, 1, 2], np.zeros(3), np.ones(3), 1.0), 2 / 3, "a toy coverage")
low = Xv[:, 0] < np.median(Xv[:, 0])
check(gp.coverage(yv[low], mv[low], sv[low]) > gp.coverage(yv[~low], mv[~low], sv[~low]) + 0.1,
      "but not equally: one noise level for all is too wide for low fat and too narrow for high fat")
report("test_gp")
