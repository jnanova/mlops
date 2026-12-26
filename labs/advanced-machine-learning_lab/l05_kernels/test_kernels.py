"""Tests of kernels.py (Lab 5). Run: make test (or python3 test_kernels.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.kernel_ridge import KernelRidge  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from sklearn.metrics.pairwise import rbf_kernel  # noqa: E402

import labdata  # noqa: E402
import mlhelp  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import kernels as K  # noqa: E402

rng = np.random.default_rng(0)
X = rng.normal(size=(40, 3))

# 5.1
G = K.rbf_gram(X, X, 0.5)
check(np.allclose(G, rbf_kernel(X, gamma=0.5)), "the same as scikit-learn's rbf_kernel")
check(np.allclose(np.diag(G), 1) and np.allclose(G, G.T), "ones on the diagonal, symmetric")
check(np.linalg.eigvalsh(G).min() > -1e-10, "positive semi-definite: no negative eigenvalue")
check_eq(K.rbf_gram(X[:5], X, 1.0).shape, (5, 40), "new points by training points")

# 5.2
Y = rng.normal(size=(7, 2))
F = K.phi2(Y)
check(np.allclose(F @ F.T, (Y @ Y.T + 1) ** 2), "phi(x) . phi(z) = (x . z + 1)^2: the kernel trick")

# 5.3, 5.4
x, y = mlhelp.curve(40, 0.3, seed=0)
Kt = K.rbf_gram(x, x, 10.0)
a = K.krr_fit(Kt, y, 0.1)
grid = np.linspace(0, 1, 101).reshape(-1, 1)
f = K.krr_predict(K.rbf_gram(grid, x, 10.0), a)
sk = KernelRidge(alpha=0.1, kernel="rbf", gamma=10.0).fit(x, y)
check(np.allclose(f, sk.predict(grid)), "the same predictions as KernelRidge")
check(np.mean((f - mlhelp.f_true(grid.ravel())) ** 2) < 0.05, "close to the true curve")
mse = [np.mean((K.krr_predict(Kt, K.krr_fit(Kt, y, lam)) - y) ** 2) for lam in (10.0, 0.1, 1e-6)]
check(mse[0] > mse[1] > mse[2], "a smaller penalty: a closer fit to the training points")

# 5.5
p = labdata.load_release()
Xa, ya, Xv, yv = K.frames_satfat(p)
check_eq(Xa.shape, (3000, 6), "3,000 products to fit")
r = K.satfat_models(Xa, ya, Xv, yv)
check_eq(list(r.index), ["Ridge", "KernelRidge", "Nystroem + Ridge"], "three models")
check(r.loc["KernelRidge", "R2"] > r.loc["Ridge", "R2"] + 0.05, "the kernel finds what a straight line cannot")
check(r.loc["Nystroem + Ridge", "R2"] > r.loc["KernelRidge", "R2"] - 0.05, "300 landmarks come close")

# 5.6
Xr, yr = mlhelp.rings(400, seed=0)
Z1, Z2 = K.kpca_rings(Xr)
auc = lambda z: max(roc_auc_score(yr, z), 1 - roc_auc_score(yr, z))  # noqa: E731
check(Z1.shape == (400, 2) and Z2.shape == (400, 3), "two linear and three kernel coordinates")
check(max(auc(Z1[:, 0]), auc(Z1[:, 1])) < 0.65, "no linear coordinate tells the rings apart")
check(auc(Z2[:, 2]) > 0.95, "the third kernel coordinate does: it measures the distance from the centre")
report("test_kernels")
