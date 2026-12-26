"""Tests of grader.py (Lab 6). Run: make test (or python3 test_grader.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import sec  # noqa: E402
import grader as G  # noqa: E402

sec.seed(6)
sec.threads(1)
# a biscuit: 480 kcal, fat 20, sat 9, carbs 68, sugars 28, fibre 2, protein 7, salt 0.8
b = np.array([[480.0, 20.0, 9.0, 68.0, 28.0, 2.0, 7.0, 0.8]])
# 6.1
check(abs(G.computed_energy(b)[0] - (180 + 272 + 28 + 4)) < 1e-9, "9 fat + 4 carbs + 4 protein + 2 fibre")
# 6.2
check(G.feasible(b)[0], "the biscuit's label passes")
bad = b.copy()
bad[0, 2] = 25
check(not G.feasible(bad)[0], "saturated fat above fat fails")
bad = b.copy()
bad[0, 4] = 70
check(not G.feasible(bad)[0], "sugars above carbohydrates fail")
bad = b.copy()
bad[0, 0] = 300
check(not G.feasible(bad)[0], "an energy far from the nutrients fails")
bad = b.copy()
bad[0, 7] = -0.1
check(not G.feasible(bad)[0], "a negative value fails")
# 6.3
p = G.project(b * np.array([[1, 1, 1, 1, 0.1, 5, 1, 0]]), b, 0.3)
check(abs(p[0, 4] - 28 * 0.7) < 1e-9 and abs(p[0, 5] - 2.6) < 1e-9, "edits clipped to 30% of the truth")
check(abs(p[0, 7] - 0.3) < 1e-9, "a small value may move by 0.5 g")
check(G.feasible(p)[0], "a projected declaration passes the checks")
q = G.project(np.array([[480.0, 30.0, 12.0, 60.0, 70.0, 2.0, 7.0, 0.8]]), b, 1.0)
check(q[0, 4] <= q[0, 3] and q[0, 2] <= q[0, 1], "the parts stay within their wholes")
ratio = b[0, 0] / G.computed_energy(b)[0]
check(abs(q[0, 0] - ratio * G.computed_energy(q)[0]) < 1e-6, "the energy keeps the true label's ratio")
big = np.array([[400.0, 40.0, 10.0, 60.0, 5.0, 1.0, 10.0, 1.0]])
r = G.project(big * np.array([[1, 1.3, 1, 1.3, 1, 1, 1.3, 1]]), big, 0.3)
check(r[0, 1] + r[0, 3] + r[0, 6] + r[0, 7] <= 100 + 1e-9, "the four main nutrients never exceed 100 g")


class Lin:
    """A grader whose logit is -0.2 sugars + 1.0 fibre - 2 (P(good) > 0.5 when fibre - 0.2 sugars > 2)."""

    def logit(self, X):
        return -0.2 * X[:, 4] + 1.0 * X[:, 5] - 2.0

    def prob(self, X):
        X = np.atleast_2d(X)
        return 1 / (1 + np.exp(-(-0.2 * X[:, 4] + 1.0 * X[:, 5] - 2.0)))


# 6.4 and 6.5
d, ok = G.pgd_tabular(Lin(), b, limit=0.3, steps=40, lr=0.05)
check(not ok[0], "within 30% the biscuit cannot be graded good by this grader (fibre 2.6, sugars 19.6)")
d, ok = G.pgd_tabular(Lin(), b, limit=1.0, steps=40, lr=0.05)
check(ok[0] and G.feasible(d)[0], "with a limit of 100% the attack succeeds, and the label passes")
check(d[0, 4] < b[0, 4] and d[0, 5] > b[0, 5], "it lowered sugars and raised fibre")
x, ok, moves, n = G.greedy(Lin().prob, b[0], limit=1.0, step=0.1, max_moves=40)
check(ok and moves > 0 and n == 1 + 14 * moves, "greedy: 14 candidates a move, success with a limit of 100%")
x, ok, moves, n = G.greedy(Lin().prob, b[0], limit=0.3, step=0.1, max_moves=40)
check(not ok, "and fails within 30%")
# 6.6 and 6.7
if G.MONOTONE is None:
    raise NotImplementedError("TODO 6.6")
check_eq(len(G.MONOTONE), 8, "one direction for each nutrient")
check(G.MONOTONE[4] == -1 and G.MONOTONE[5] == 1 and G.MONOTONE[7] == -1, "sugars and salt -1, fibre +1")
xo = b[0]
xn = xo.copy()
xn[4] += 2           # more sugars
xn[5] -= 0.5         # less fibre
xn[1] += 3           # more fat: not constrained
check_eq(G.wrong_way(xo, xn), [4, 5], "more sugars and less fibre are the wrong way; fat is free")
report("test_grader")
