"""Tests of dp.py (Lab 4). Run: make test (or python3 test_dp.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import dp  # noqa: E402
import envs  # noqa: E402

T, R = dp.model(dp.corner_grid(), 16, 4)
rand = np.full((16, 4), 0.25)

# 4.1
v1, n1 = dp.evaluate(T, R, rand, 1.0, theta=0.0, max_sweeps=1)
check(n1 == 1 and np.allclose(v1, [0] + [-1] * 14 + [0]), "one sweep from v = 0: -1 everywhere but the corners")
v3, _ = dp.evaluate(T, R, rand, 1.0, theta=0.0, max_sweeps=3)
check(np.allclose(np.round(v3[[1, 2, 3, 5]], 1), [-2.4, -2.9, -3.0, -2.9]), "Figure 4.1, k = 3")
v, n = dp.evaluate(T, R, rand, 1.0, theta=1e-6)
check(np.allclose(v.reshape(4, 4), [[0, -14, -20, -22], [-14, -18, -20, -20], [-20, -20, -18, -14],
                                    [-22, -20, -14, 0]], atol=1e-4), "Figure 4.1, k = infinity")
vi, ni = dp.evaluate(T, R, rand, 1.0, theta=1e-6, in_place=True)
check(np.allclose(vi, v, atol=1e-4) and ni < n, "in place: the same values in fewer sweeps")
g = envs.GridWorld()
Tg, Rg = dp.model(g.P, 25, 4)
pg = np.full((25, 4), 0.25)
check(np.allclose(dp.evaluate(Tg, Rg, pg, 0.9)[0], dp.solve(Tg, Rg, pg, 0.9), atol=1e-8), "sweeps = linear solve")

# 4.2
pi = dp.improve(T, R, v, 1.0)
check(pi.shape == (16, 4) and np.allclose(pi.sum(axis=1), 1) and set(np.unique(pi)) <= {0.0, 1.0},
      "a deterministic policy")
check(pi[1].argmax() == 0 and pi[4].argmax() == 3 and pi[14].argmax() == 2 and pi[11].argmax() == 1,
      "next to a corner: step into it")
old = np.zeros((16, 4))
old[:, 3] = 1.0                                     # up everywhere
kept = dp.improve(T, R, v, 1.0, old=old)
check(kept[4].argmax() == 3 and kept[1].argmax() == 0, "a tie keeps the old action; a better action replaces it")

# 4.3
pi_star, v_star, it = dp.policy_iteration(Tg, Rg, 0.9)
check(np.allclose(np.round(v_star, 1)[[0, 1, 2, 24]], [22.0, 24.4, 22.0, 11.7]), "the gridworld's v* (Figure 3.5)")
check(2 <= it <= 10, "policy iteration ends in a few iterations (%d)" % it)
q = Rg + 0.9 * Tg @ v_star
check(np.allclose(q.max(axis=1), v_star), "v* satisfies the Bellman optimality equation")

# 4.4
v_vi, pi_vi, deltas = dp.value_iteration(Tg, Rg, 0.9, theta=1e-10)
check(np.allclose(v_vi, v_star, atol=1e-8), "value iteration finds the same v*")
check(deltas[-1] < 1e-10 and deltas[0] > deltas[-1], "the largest change falls below theta")
check(np.allclose((Rg + 0.9 * Tg @ v_star)[np.arange(25), pi_vi.argmax(axis=1)], v_star), "its policy is optimal")
ratio = np.array(deltas[5:40]) / np.array(deltas[4:39])
check(np.all(ratio <= 0.9 + 1e-9), "each sweep shrinks the largest change by gamma or more")
lake = gym.make("FrozenLake-v1")
Tl, Rl = dp.model(lake.unwrapped.P, 16, 4)
vl, pl, _ = dp.value_iteration(Tl, Rl, 0.99)
pp, vp, _ = dp.policy_iteration(Tl, Rl, 0.99)
check(np.allclose(vl, vp, atol=1e-7) and abs(vl[0] - 0.5420) < 1e-3, "FrozenLake: v*(start) = 0.542, gamma 0.99")
check(np.array_equal(pl.argmax(axis=1)[[0, 4, 8, 9, 10, 13, 14]], [0, 0, 3, 1, 0, 2, 1]),
      "FrozenLake: the cautious policy (left at the start, away from the holes)")

# 4.5
check_eq(dp.reorder_rule([8, 7, 6, 5, 4, 3, 2, 1, 0, 0, 0]), (7, 8), "order up to 8 every day: s = 7, S = 8")
check_eq(dp.reorder_rule([17, 16, 15, 0, 0, 0]), (2, 17), "s = 2, S = 17")
check_eq(dp.reorder_rule([0, 0, 0]), None, "never ordering is not of the form")
check_eq(dp.reorder_rule([6, 6, 6, 0]), None, "a fixed order is not of the form")
check_eq(dp.reorder_rule([5, 4, 0, 2, 0]), None, "ordering again higher up is not of the form")
c = envs.Canteen()
Tc, Rc = dp.model(c.P, 21, 21)
vc, pc, _ = dp.value_iteration(Tc, Rc, 0.99, theta=1e-8)
check_eq(dp.reorder_rule(pc.argmax(axis=1)), (2, 17), "the canteen's optimal policy, fee Rs 40")
report("test_dp")
