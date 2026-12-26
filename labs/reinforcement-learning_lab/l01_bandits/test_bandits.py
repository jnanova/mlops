"""Tests of bandits.py (Lab 1). Run: make test (or python3 test_bandits.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import bandits as B  # noqa: E402

rng = np.random.default_rng(1)

# given
tb = B.Testbed(2000, 10, np.random.default_rng(0))
check(tb.means.shape == (2000, 10) and abs(tb.means.mean()) < 0.05 and abs(tb.means.std() - 1) < 0.05,
      "the testbed's true values are N(0, 1)")

# 1.1
x = np.array([[1.0, 3.0, 3.0, 0.0]] * 4000)
got = B.argmax_random(x, rng)
check(set(got.tolist()) == {1, 2}, "only the tied largest entries are chosen")
check(abs((got == 1).mean() - 0.5) < 0.04, "each of two tied arms about half the time")
check_eq(B.argmax_random(np.array([[0.0, 5.0, 1.0]]), rng).tolist(), [1], "a single largest entry")

# 1.2
q, n = np.zeros((2, 3)), np.zeros((2, 3))
for r in (2.0, 4.0, 9.0):
    B.update(q, n, np.array([1, 2]), np.array([r, r]))
check(np.allclose(q[0], [0, 5, 0]) and n[0, 1] == 3, "sample average of 2, 4 and 9 is 5, three pulls counted")
q2, n2 = np.zeros((1, 2)), np.zeros((1, 2))
for r in (1.0, 1.0):
    B.update(q2, n2, np.array([0]), np.array([r]), alpha=0.5)
check(abs(q2[0, 0] - 0.75) < 1e-12, "constant step 0.5: 0 -> 0.5 -> 0.75")

# 1.3
q = np.tile(np.array([0.0, 1.0, 0.5]), (20000, 1))
a = B.eps_greedy(q, 0.3, rng)
check(abs((a == 1).mean() - (0.7 + 0.1)) < 0.015, "greedy arm chosen 1 - eps + eps / k of the time")
check(abs((a == 0).mean() - 0.1) < 0.01, "another arm chosen eps / k of the time")
check(np.all(B.eps_greedy(q[:50], 0.0, rng) == 1), "eps = 0 is greedy")

# 1.4
q = np.array([[0.5, 0.2, 0.9], [0.5, 0.2, 0.9]])
n = np.array([[10.0, 1.0, 0.0], [10.0, 1.0, 50.0]])
a = B.ucb(q, n, 61, 2.0, rng)
check_eq(int(a[0]), 2, "an arm never tried comes first")
bound = q[1] + 2 * np.sqrt(np.log(61) / n[1])
check_eq(int(a[1]), int(np.argmax(bound)), "otherwise the largest upper bound (the rarely tried arm 1 here)")

# 1.5
s = np.array([[0.0, 30.0]] * 3000)
n = np.array([[0.0, 9.0]] * 3000)
a = B.thompson_gauss(s, n, rng)
p1 = (a == 1).mean()                     # P(N(3, 0.1) > N(0, 1)) = Phi(3 / sqrt(1.1)) = 0.9979
check(0.99 < p1 <= 1.0, "arm 1 (posterior N(3, 0.1)) almost always beats an untried arm (N(0, 1))")
a = B.thompson_gauss(np.array([[1.0, 1.0]] * 4000), np.array([[1.0, 1.0]] * 4000), rng)
check(abs((a == 0).mean() - 0.5) < 0.04, "two equal posteriors: each wins half the time")

# 1.6
wins = np.array([[3.0, 30.0]] * 4000)
n = np.array([[10.0, 100.0]] * 4000)
a = B.thompson_bernoulli(wins, n, rng)
d = np.random.default_rng(5)
mc = (d.beta(4, 8, 200000) > d.beta(31, 71, 200000)).mean()
check(abs((a == 0).mean() - mc) < 0.03, "arm 0 chosen as often as P(Beta(4, 8) > Beta(31, 71)) = %.3f" % mc)

# 1.7
p = B.softmax(np.array([[0.0, np.log(3.0)], [1000.0, 1000.0]]))
check(np.allclose(p, [[0.25, 0.75], [0.5, 0.5]]), "softmax of (0, ln 3) is (1/4, 3/4); no overflow at 1000")

# 1.8
h = np.zeros((1, 4))
B.gradient_update(h, np.array([2]), np.array([3.0]), np.array([1.0]), 0.1)
check(np.allclose(h, [[-0.05, -0.05, 0.15, -0.05]]), "r above the baseline: the chosen arm up, the others down")
check(abs(h.sum()) < 1e-12, "the preferences keep their sum")

# 1.9
means = np.array([[0.0, 1.0, 0.5]])
acts = np.array([[0], [1], [2], [2]])
check(np.allclose(B.regret(means, acts)[:, 0], [1.0, 1.0, 1.5, 2.0]), "regret 1, 0, 0.5, 0.5 summed")

report("test_bandits")
