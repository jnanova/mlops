"""Tests of contextual.py (Lab 2). Run: make test (or python3 test_contextual.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import contextual as C  # noqa: E402

rng = np.random.default_rng(2)
df = C.load_foods()
check_eq(len(df), 4799, "products in data/foods.csv")

# 2.1
X = C.contexts(df)
check_eq(X.shape, (4799, 10), "one row of 10 numbers per product")
check(np.allclose(X[:, 0], 1) and np.allclose(X[:, 1:9].mean(axis=0), 0, atol=1e-9)
      and np.allclose(X[:, 1:9].std(axis=0), 1), "ones, then eight columns of mean 0 and sd 1")
check(set(np.unique(X[:, 9])) == {0.0, 1.0} and abs(X[:, 9].mean() - df["fibre_given"].mean()) < 1e-12,
      "the last column is fibre_given")
check(abs(X[0, 1] - (np.log1p(392.34) - np.log1p(df["energy_kcal"]).mean()) / np.log1p(df["energy_kcal"]).std(ddof=0)) < 1e-9,
      "energy of the first product: log1p, then standardised")

# 2.2, 2.3
d = 4
lu = C.LinUCB(3, d, alpha=1.0, lam=2.0)
xs = rng.normal(size=(40, d))
A = 2.0 * np.eye(d)
bb = np.zeros(d)
for x in xs:
    r = float(x[0] > 0)
    lu.update(x, 1, r)
    A += np.outer(x, x)
    bb += r * x
check(np.allclose(lu.Ainv[1], np.linalg.inv(A)), "Sherman-Morrison keeps the exact inverse of A_1")
check(np.allclose(lu.b[1], bb) and np.allclose(lu.Ainv[0], np.eye(d) / 2), "b_1 summed; arm 0 untouched")
x = xs[0]
theta1 = np.linalg.solve(A, bb)
u = np.array([0 + np.sqrt(x @ x / 2), theta1 @ x + np.sqrt(x @ np.linalg.solve(A, x)), np.sqrt(x @ x / 2)])
got = [lu.choose(x, rng) for _ in range(200)]
want = set(np.flatnonzero(np.isclose(u, u.max())).tolist())
check(set(got) == want, "the arm(s) with the largest upper bound: %s" % sorted(want))
lu0 = C.LinUCB(3, d, alpha=0.0)
check(set(lu0.choose(x, rng) for _ in range(300)) == {0, 1, 2}, "untrained, alpha = 0: a three-way tie, at random")

# 2.4, 2.5
target = np.array([0, 1, 1, 2])
logged = np.array([0, 1, 2, 2])
r = np.array([1.0, 0.0, 1.0, 1.0])
p = np.array([0.5, 0.25, 0.5, 0.2])
check(abs(C.ips(target, logged, r, p) - (1 / 0.5 + 0 + 1 / 0.2) / 4) < 1e-12, "IPS: (2 + 0 + 5) / 4")
check(abs(C.snips(target, logged, r, p) - (2 + 5) / (2 + 4 + 5)) < 1e-12, "SNIPS: (2 + 5) / (2 + 4 + 5)")
check_eq(C.snips(np.array([1, 1]), np.array([0, 0]), np.array([1.0, 1.0]), np.array([0.5, 0.5])), 0.0,
         "SNIPS with no matches")

# 2.6
Xs = np.column_stack([np.ones(30), rng.normal(size=30)])
lg = np.repeat([0, 1], 15)
rr = np.where(lg == 0, 0.2 + 0.1 * Xs[:, 1], 0.7 - 0.3 * Xs[:, 1])
rh = C.fit_rewards(Xs, lg, rr, 2, lam=1e-9)
check(np.allclose(rh[:, 0], 0.2 + 0.1 * Xs[:, 1], atol=1e-6) and np.allclose(rh[:, 1], 0.7 - 0.3 * Xs[:, 1], atol=1e-6),
      "a tiny lam recovers exact linear rewards, arm by arm, at every row")
rh2 = C.fit_rewards(Xs, lg, rr, 3, lam=1.0)
check(np.allclose(rh2[:, 2], 0), "an arm never logged predicts 0")

# 2.7, 2.8
rhat = np.array([[0.9, 0.1, 0.0], [0.2, 0.3, 0.5], [0.4, 0.4, 0.2], [0.0, 0.0, 0.6]])
check(abs(C.direct(target, rhat) - (0.9 + 0.3 + 0.4 + 0.6) / 4) < 1e-12, "DM: the model's value of the target's arms")
dr = C.doubly_robust(target, logged, r, p, rhat)
want = np.mean([0.9 + (1 - 0.9) / 0.5, 0.3 + (0 - 0.3) / 0.25, 0.4, 0.6 + (1 - 0.6) / 0.2])
check(abs(dr - want) < 1e-12, "DR: the model plus the weighted errors where the logger agreed")
check(abs(C.doubly_robust(target, logged, r, p, np.zeros((4, 3))) - C.ips(target, logged, r, p)) < 1e-12,
      "DR with a model of zeros is IPS")

report("test_contextual")
