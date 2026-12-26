"""Tests of em.py (Lab 2). Run: make test (or python3 test_em.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402

import labdata  # noqa: E402
import mlhelp  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import em  # noqa: E402

x, z = mlhelp.mixture_1d(600, seed=0)
w0, mu0, sd0 = np.ones(3) / 3, np.array([-1.0, 0.0, 1.0]), np.ones(3)

# 2.1
r = em.e_step(x, w0, mu0, sd0)
check_eq(r.shape, (600, 3), "one row for each point, one column for each component")
check(np.allclose(r.sum(axis=1), 1) and r.min() >= 0, "each row is a probability distribution")
check(r[np.argmin(x)].argmax() == 0 and r[np.argmax(x)].argmax() == 2, "the leftmost point belongs to the left component")

# 2.2
onehot = np.eye(3)[z]
w, mu, sd = em.m_step(x, onehot)
check(np.allclose(w, np.bincount(z) / 600) and np.allclose(mu, [x[z == k].mean() for k in range(3)]),
      "with certain responsibilities: the shares and the plain means")
check(np.allclose(sd, [x[z == k].std() for k in range(3)]), "and the plain standard deviations")

# 2.3
check(abs(em.log_likelihood([0.0], [1.0], [0.0], [1.0]) + 0.5 * np.log(2 * np.pi)) < 1e-12, "one point at the centre")
check(np.isfinite(em.log_likelihood([500.0], [0.5, 0.5], [0.0, 1.0], [1.0, 1.0])), "far points do not underflow")

# 2.4
w, mu, sd, hist = em.em(x, w0, mu0, sd0, 200)
check_eq(len(hist), 201, "the start and 200 rounds")
check(np.all(np.diff(hist) > -1e-8), "the log-likelihood never falls")
check(np.allclose(np.sort(mu), mlhelp.MIX_MU, atol=0.25), "EM finds the true means")
check(np.allclose(w[np.argsort(mu)], mlhelp.MIX_W, atol=0.06), "and the true weights")

# 2.5
p = labdata.load_release()
e = labdata.split(p)[0]["energy_kcal"].to_numpy()
b = em.bic_table(e, range(1, 6))
check_eq(list(b.columns), ["BIC", "AIC"], "two columns")
check_eq(int(b["BIC"].idxmin()), 3, "BIC: three kinds of energy (drinks, foods, fats)")

# 2.6
c = em.hard_em(x, [-1.0, 0.0, 1.0])
km = np.sort(KMeans(3, init=np.array([[-1.0], [0.0], [1.0]]), n_init=1).fit(x.reshape(-1, 1)).cluster_centers_.ravel())
check(np.allclose(c, km, atol=1e-6), "hard EM from the same start gives the centres of k-means (Lloyd)")
report("test_em")
