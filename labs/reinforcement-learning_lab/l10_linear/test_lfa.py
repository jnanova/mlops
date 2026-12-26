"""Tests of lfa.py (Lab 10). Run: make test (or python3 test_lfa.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import lfa  # noqa: E402

true = lfa.walk_true_values()
check(np.isclose(true[499] + true[500], 0, atol=1e-9) and true[0] < -0.9, "the walk's values: odd about the middle")

# 10.1
w = lfa.gradient_mc([(np.array([500, 450, 120]), -1.0)], 10, 0.5)
check(np.allclose(w, [0, -0.5, 0, 0, -0.75, 0, 0, 0, 0, 0]), "group 4 updated twice, group 1 once, towards -1")
eps = lfa.walk_episodes(5000, seed=0)
w = lfa.gradient_mc(eps, 10, 2e-4)
group_true = true.reshape(10, 100).mean(axis=1)
check(np.all(np.diff(w) > 0) and abs(w[0] - group_true[0]) < 0.15, "increasing across the groups, near the truth")

# 10.2
w = lfa.semi_td([(np.array([500, 450, 120]), -1.0)], 10, 0.5)
check(np.allclose(w, [0, -0.5, 0, 0, 0, 0, 0, 0, 0, 0]), "TD: only the last step's target is a reward")
w = lfa.semi_td(eps, 10, 2e-3)
check(np.all(np.diff(w) > 0) and abs(w[0]) < abs(group_true[0]), "TD: increasing, pulled towards 0 at the ends")

# 10.3
c = lfa.TileCoder([0.0, 0.0], [1.0, 1.0], tiles=4, tilings=4)
check_eq(c.size, 4 * 25, "4 tilings of (4 + 1)^2 tiles")
idx = c.indices([0.3, 0.7])
check(len(idx) == 4 and len(set(idx // 25)) == 4 and np.all((idx >= 0) & (idx < 100)), "one tile in each tiling")
check(len(set(c.indices([0.3, 0.7])) & set(c.indices([0.31, 0.71]))) >= 3, "nearby points share most tiles")
check(len(set(c.indices([0.3, 0.7])) & set(c.indices([0.9, 0.1]))) == 0, "distant points share none")
check(np.all(c.indices([1.0, 1.0]) < 100) and np.all(c.indices([0.0, 0.0]) >= 0), "the corners stay inside")
c1 = lfa.TileCoder([0.0], [1.0], tiles=10, tilings=1)
check_eq(list(c1.indices([0.35])), [3], "one tiling, no offset: the tile of 0.35 is 3")

# 10.4
car = gym.make("MountainCar-v0", max_episode_steps=5000)
coder = lfa.TileCoder([-1.2, -0.07], [0.6, 0.07])
steps, W = lfa.sarsa_mountain(car, 60, 0.5, coder, seed=0)
check(steps[0] > 300 and steps[-10:].mean() < 300, "the car learns to climb in 60 episodes (%d -> %.0f steps)"
      % (steps[0], steps[-10:].mean()))
check(W.shape == (3, coder.size) and np.all(np.isfinite(W)) and W.min() < -1, "one weight vector per action")
s2, _ = lfa.sarsa_mountain(car, 5, 0.5, coder, seed=2)
s3, _ = lfa.sarsa_mountain(car, 5, 0.5, coder, seed=2)
check(np.array_equal(s2, s3), "repeatable")

# 10.5
h = lfa.baird(1000, 0.01)
check(h.shape == (1001, 8) and np.allclose(h[0], [1, 1, 1, 1, 1, 1, 10, 1]), "the weights from the start")
check(np.abs(h[-1]).max() > 50, "semi-gradient off-policy TD: the weights grow without bound")
t = lfa.baird(1000, 0.005, beta=0.05)
check(np.abs(t[-1]).max() < 10, "TDC: the weights stay bounded")
check(np.array_equal(lfa.baird(50, 0.01, seed=3), lfa.baird(50, 0.01, seed=3)), "repeatable")
report("test_lfa")
