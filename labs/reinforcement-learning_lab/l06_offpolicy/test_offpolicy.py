"""Tests of offpolicy.py (Lab 6). Run: make test (or python3 test_offpolicy.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import envs  # noqa: E402
import rl  # noqa: E402
import offpolicy as O  # noqa: E402

# 6.1
env = O.make_blackjack()
G, rho = O.blackjack_logs(env, 4000, seed=0)
check(G.shape == (4000,) and set(np.unique(G)) <= {-1.0, 0.0, 1.0}, "one return per game, in {-1, 0, 1}")
check(set(np.unique(rho)) <= {0.0} | {2.0 ** k for k in range(1, 10)}, "ratios are 0 or powers of 2")
check(0.08 < (rho > 0).mean() < 0.25, "about one game in seven follows the target policy throughout")
check((rho == 0).sum() > 0 and np.all(rho[rho > 0] >= 4), "the target hits from 13 at least once: ratio >= 4")
G2, rho2 = O.blackjack_logs(env, 4000, seed=0)
check(np.array_equal(G, G2) and np.array_equal(rho, rho2), "the same seed, the same logs")

# 6.2
o, w = O.running_is(np.array([1.0, -1.0, 0.5, 2.0]), np.array([2.0, 0.0, 1.0, 1.0]))
check(np.allclose(o, [2.0, 1.0, 2.5 / 3, 4.5 / 4]), "ordinary: sum rho G / n")
check(np.allclose(w, [1.0, 1.0, 2.5 / 3, 4.5 / 4]), "weighted: sum rho G / sum rho")
o, w = O.running_is(np.array([1.0, 1.0]), np.array([0.0, 0.0]))
check(np.allclose(w, 0.0) and np.all(np.isfinite(w)), "weighted is 0, not nan, before any ratio is positive")
o, w = O.running_is(G, rho)
check(abs(w[-1] + 0.2772) < 0.1 and abs(o[-1] + 0.2772) < 0.15, "both near the exact value -0.2772")

# 6.3
G, rho = O.loop_logs(200_000, rl.rng(0))
check(np.all((rho == 0) | (G == 1)) and np.all(np.log2(rho[rho > 0]) % 1 == 0), "rho is 0 or 2^L with G = 1")
check(abs((G == 1).mean() - 0.05 / 0.55) < 0.005, "an episode ends by going left with probability 1/11")
o, w = O.running_is(G, rho)
check(w[-1] == 1.0, "weighted importance sampling: exactly 1 once a left ending is seen")
check(rho.max() >= 2 ** 10, "a few ratios of 1,024 or more: the source of the infinite variance")

# 6.4
envs.register()
canteen = gym.make("Canteen-v0", max_episode_steps=1000)
target = np.array([17 - s if s <= 2 else 0 for s in range(21)])
R, W = O.canteen_logs(canteen, target, 0.1, 10, 400, seed=0)
check(R.shape == (400, 10) and W.shape == (400, 10), "rewards and ratios, (episodes, days)")
match = 1 / (0.9 + 0.1 / 21)
check(np.all(np.isclose(W, 0) | np.isclose(W, match)), "a day's ratio is 0 or 1/(0.9 + 0.1/21)")
R0, W0 = O.canteen_logs(canteen, target, 0.0, 10, 50, seed=3)
check(np.allclose(W0, 1.0), "eps = 0: the logs follow the target, every ratio is 1")
check(np.allclose(O.ordinary_is(R0, W0, 0.9), O.per_decision_is(R0, W0, 0.9)), "eps = 0: the two agree")
Rs = np.array([[1.0, 2.0, 3.0]])
Ws = np.array([[2.0, 0.5, 0.0]])
check(np.isclose(O.ordinary_is(Rs, Ws, 0.5)[0], 0.0), "ordinary: one zero ratio wipes the episode")
check(np.isclose(O.per_decision_is(Rs, Ws, 0.5)[0], 2 * 1 + 0.5 * 1 * 2), "per decision: 2*1 + 0.5*(2*0.5)*2")
c = envs.Canteen()
T, Rm = envs.model(c.P, 21, 21)
pi = np.zeros((21, 21))
pi[np.arange(21), target] = 1
v = np.zeros(21)
for _ in range(10):
    v = (pi * Rm).sum(axis=1) + 0.99 * np.einsum("sa,sat->st", pi, T) @ v
pd = O.per_decision_is(R, W, 0.99)
check(abs(pd.mean() - v[0]) < 4 * pd.std() / np.sqrt(len(pd)), "per-decision IS agrees with the 10-day value")

# 6.5
est, lo, hi = O.wis_interval(np.array([1.0, 0.0, 1.0, 1.0]), np.array([1.0, 1.0, 1.0, 1.0]), n_boot=500)
check(np.isclose(est, 0.75) and 0.0 <= lo <= 0.75 <= hi <= 1.0, "equal weights: the mean, and an interval in [0, 1]")
G, rho = O.blackjack_logs(env, 3000, seed=7)
est, lo, hi = O.wis_interval(G, rho, n_boot=1000, seed=1)
check(lo < est < hi and hi - lo < 0.4, "an interval around the weighted estimate")
check(O.wis_interval(G, rho, n_boot=300, seed=4) == O.wis_interval(G, rho, n_boot=300, seed=4), "repeatable")
report("test_offpolicy")
