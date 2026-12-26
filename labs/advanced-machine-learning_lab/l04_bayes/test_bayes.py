"""Tests of bayes.py (Lab 4). Run: make test (or python3 test_bayes.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import bayes  # noqa: E402

# 4.1
q = bayes.beta_posterior(1, 1)
check(q["a"] == 2 and q["b"] == 1 and abs(q["mean"] - 2 / 3) < 1e-12, "one NOVA 4 product, flat prior: Beta(2, 1), mean 2/3")
check(q["lo"] > 0.1 and q["hi"] < 1 and q["hi"] > 0.98, "a wide interval: one product says little")
q2 = bayes.beta_posterior(60, 100)
check(q2["hi"] - q2["lo"] < 0.2 and q2["lo"] < 0.6 < q2["hi"], "100 products: a narrow interval around 0.6")

p = labdata.load_release()
t = bayes.brand_table(p)
check_eq(len(t), 1396, "brands with a NOVA group")
check((t["n"] == 1).sum() > 900, "most brands have a single product")

# 4.2
a, b = bayes.fit_prior(t)
check(0.3 < a < 0.6 and 0.25 < b < 0.5, "a U-shaped prior: most brands are all or nothing")

# 4.3
s = bayes.shrink(t, a, b)
check_eq(list(s.columns), ["n", "k", "raw", "shrunk"], "two new columns")
one = s[s["n"] == 1]
check(one["shrunk"].between(0.2, 0.9).all() and set(one["raw"]) <= {0.0, 1.0}, "one product: shrunk far from 0 or 1")
big = s[s["n"] >= 50]
check(np.allclose(big["raw"], big["shrunk"], atol=0.02), "large brands hardly move")

# 4.4, 4.5
rng = np.random.default_rng(0)
X = rng.normal(size=(50, 2))
y = X @ [2.0, -1.0] + rng.normal(0, 0.5, 50)
m, S = bayes.blr_posterior(X, y, alpha=1.0, beta=4.0)
check(np.allclose(m, np.linalg.solve(X.T @ X + 0.25 * np.eye(2), X.T @ y)), "the posterior mean is ridge with lambda = alpha / beta")
check(np.allclose(S, S.T) and np.all(np.linalg.eigvalsh(S) > 0), "the covariance is symmetric and positive definite")
mu, sd = bayes.blr_predict(m, S, 4.0, np.array([[0.0, 0.0], [10.0, 10.0]]))
check(abs(sd[0] - 0.5) < 0.01 and sd[1] > sd[0] * 1.2, "near the data: the noise; far from it: more doubt")
m0, S0 = bayes.blr_posterior(X[:0], y[:0], alpha=1.0, beta=4.0)
check(np.allclose(m0, 0) and np.allclose(S0, np.eye(2)), "with no data, the posterior is the prior")

# 4.6
f, model = bayes.energy_factors(p)
check(np.allclose(f["factor"], [9, 4, 4], atol=0.1), "the factors 9, 4 and 4, from the data")
check((f["sd"] < 0.03).all(), "and very sure of them, with 8,000 products")
f30, _ = bayes.energy_factors(p, 30, seed=0)
check((f30["sd"] > 2 * f["sd"]).all() and np.allclose(f30["factor"], [9, 4, 4], atol=0.5), "30 products: less sure, still close")
report("test_bayes")
