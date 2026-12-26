"""Tests of td.py (Lab 7). Run: make test (or python3 test_td.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

from labtest import check, report  # noqa: E402
import td  # noqa: E402

true5 = td.RandomWalk(5).true_values()
check(np.allclose(true5, np.arange(1, 6) / 6), "the 5-state walk: 1/6 to 5/6")
true19 = td.RandomWalk(19, -1.0).true_values()
check(np.allclose(true19, np.arange(-9, 10) / 10), "the 19-state walk: -0.9 to 0.9")

# 7.1
V = np.full(5, 0.5)
ep = [(2, 0.0, 3, False), (3, 0.0, 4, False), (4, 1.0, -1, True)]
td.td0(V, ep, 0.1)
check(np.allclose(V, [0.5, 0.5, 0.5, 0.5, 0.55]), "one episode, alpha 0.1: only E changes, by 0.1 (1 - 0.5)")
td.td0(V, ep, 0.1)
check(np.allclose(V, [0.5, 0.5, 0.5, 0.505, 0.595]), "a second time: D moves towards V(E) = 0.55")
eps = td.episodes(5, 200, seed=0)
V = np.full(5, 0.5)
for e in eps:
    td.td0(V, e, 0.05)
check(td.rms(V, true5) < 0.08, "TD(0) after 200 episodes, alpha 0.05: close to the true values")

# 7.2
V = np.full(5, 0.5)
td.mc(V, ep, 0.1)
check(np.allclose(V, [0.5, 0.5, 0.55, 0.55, 0.55]), "MC moves every visited state towards its return, 1")
V = np.full(5, 0.5)
td.mc(V, [(2, 0.0, 1, False), (1, 0.0, 2, False), (2, 0.0, 1, False), (1, 0.0, 0, False), (0, 0.0, -1, True)], 0.5)
check(np.allclose(V, [0.25, 0.125, 0.125, 0.5, 0.5]), "every visit, updated from the end backwards")

# 7.3
eps3 = [[(2, 0.0, 3, False), (3, 1.0, -1, True)], [(2, 0.0, 1, False), (1, 0.0, -1, True)]]
check(np.allclose(td.batch_mc(eps3, 5), [0, 0, 0.5, 1, 0]), "batch MC: the average returns")
check(np.allclose(td.batch_td(eps3, 5), [0, 0, 0.5, 1, 0]), "batch TD agrees when no state is shared")
eps4 = [[(0, 0.0, 1, False), (1, 0.0, -1, True)], [(1, 1.0, -1, True)], [(1, 1.0, -1, True)], [(1, 0.0, -1, True)]]
check(np.allclose(td.batch_mc(eps4, 2), [0.0, 0.5]), "Example 6.4: batch MC says V(A) = 0")
check(np.allclose(td.batch_td(eps4, 2), [0.5, 0.5]), "Example 6.4: batch TD says V(A) = V(B) = 0.5")
eps = td.episodes(5, 50, seed=3)
V = np.full(5, 0.5)
for sweep in range(3000):                       # batch TD(0), by repeated small updates
    dV = np.zeros(5)
    for e in eps:
        for s, r, s2, done in e:
            dV[s] += 0.002 * (r + (0.0 if done else V[s2]) - V[s])
    V += dV
check(np.allclose(V, td.batch_td(eps, 5), atol=1e-6), "repeated batch updates of TD(0) end at batch_td")

# 7.4
V = np.zeros(19)
ep = td.episodes(19, 1, seed=5, left=-1.0)[0]
V1 = V.copy()
td.nstep(V1, ep, 1, 0.3)
V2 = V.copy()
td.td0(V2, ep, 0.3)
check(np.allclose(V1, V2), "n = 1 is TD(0)")
V1 = np.full(19, 0.2)
td.nstep(V1, ep, 10_000, 0.3)
V2 = np.full(19, 0.2)
for t, (s, r, s2, done) in enumerate(ep):       # n beyond the episode: every-visit MC, updated in time order
    V2[s] += 0.3 * (ep[-1][1] - V2[s])
check(np.allclose(V1, V2), "n longer than the episode: the Monte Carlo return")
V1 = np.zeros(19)
ep2 = [(9, 0.0, 10, False), (10, 0.0, 11, False), (11, 0.0, 12, False), (12, 1.0, -1, True)]
V1[11] = 0.8
td.nstep(V1, ep2, 2, 0.5)
check(np.allclose(V1[9:13], [0.4, 0.0, 0.9, 0.5]), "two steps, then bootstrap from V(11) = 0.8 or V(12) = 0")

# 7.5
V1 = np.full(19, 0.1)
td.td_lambda(V1, ep, 0.0, 0.3)
V2 = np.full(19, 0.1)
td.td0(V2, ep, 0.3)
check(np.allclose(V1, V2), "lambda = 0 is TD(0)")
V = np.zeros(5)
td.td_lambda(V, [(2, 0.0, 3, False), (3, 1.0, -1, True)], 0.5, 0.1)
check(np.allclose(V, [0, 0, 0.05, 0.1, 0]), "the trace carries the last TD error back: 0.1 * 0.5 * 1 to C")
V = np.full(19, 0.0)
for e in td.episodes(19, 30, seed=1, left=-1.0):
    td.td_lambda(V, e, 0.8, 0.2)
check(td.rms(V, true19) < 0.25, "TD(0.8) learns the 19-state walk")
report("test_td")
