"""Tests of hmm.py (Lab 3). Run: make test (or python3 test_hmm.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import mlhelp  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import hmm  # noqa: E402

pi, A, B = mlhelp.LINE_START, mlhelp.LINE_TRANS, mlhelp.LINE_EMIT
s, o = mlhelp.packing_line(300, seed=0)

# 3.1
check(abs(hmm.brute_force_likelihood([1], pi, A, B) - (0.9 * 0.9 + 0.1 * 0.3)) < 1e-12, "one report: two paths")
tot = sum(hmm.brute_force_likelihood(list(seq), pi, A, B) for seq in np.ndindex(3, 3, 3))
check(abs(tot - 1) < 1e-12, "the likelihoods of all 27 sequences of three reports sum to 1")

# 3.2
alpha, c, ll = hmm.forward(o, pi, A, B)
check(np.allclose(alpha.sum(axis=1), 1), "scaled: each row sums to 1")
check(abs(np.exp(hmm.forward(o[:8], pi, A, B)[2]) - hmm.brute_force_likelihood(o[:8], pi, A, B)) < 1e-15,
      "forward agrees with brute force on 8 reports")
check(np.isfinite(ll) and ll < -200, "300 reports: log p(obs) is finite (p itself would underflow)")

# 3.3, 3.4
beta = hmm.backward(o, A, B, c)
check(np.allclose(beta[-1], 1), "the last row of beta is 1")
g = hmm.posteriors(o, pi, A, B)
check(np.allclose(g.sum(axis=1), 1) and np.allclose(g[-1], alpha[-1]), "at the end, smoothing equals filtering")
acc_post = np.mean(g.argmax(axis=1) == s)
check(acc_post > 0.85, "the posteriors find the state 85% of the time or more")

# 3.5
path = hmm.viterbi(o, pi, A, B)
check_eq(path.shape, (300,), "one state for each report")
check(np.mean(path == s) > 0.85, "Viterbi finds the state 85% of the time or more")
naive = (o != 1).astype(int)
check(np.mean(path == s) > np.mean(naive == s) + 0.1, "far better than judging each packet alone")
check(np.sum(np.diff(path) != 0) < np.sum(np.diff(naive) != 0) / 3, "and the path does not flicker")

# Baum-Welch (given), from a vague start, on a long sequence
s2, o2 = mlhelp.packing_line(5000, seed=1)
pi2, A2, B2, h = hmm.baum_welch(o2, [0.5, 0.5], [[0.8, 0.2], [0.2, 0.8]], [[0.2, 0.6, 0.2], [0.3, 0.4, 0.3]], 100)
check(np.all(np.diff(h) > -1e-6), "Baum-Welch: the likelihood never falls")
check(np.allclose(A2, A, atol=0.05) and np.allclose(B2, B, atol=0.06), "it recovers the machine from the reports alone")
report("test_hmm")
