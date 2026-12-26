"""Tests of control.py (Lab 8). Run: make test (or python3 test_control.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402

from labtest import check, report  # noqa: E402
import rl  # noqa: E402
import control as C  # noqa: E402

# 8.1
rng = rl.rng(0)
picks = [C.eps_greedy(np.array([0.0, 2.0, 1.0, 2.0]), 0.0, rng) for _ in range(400)]
check(set(picks) == {1, 3} and 150 < picks.count(1) < 250, "eps = 0: one of the tied best, at random")
picks = [C.eps_greedy(np.array([5.0, 0.0, 0.0, 0.0]), 0.2, rng) for _ in range(4000)]
check(abs(picks.count(0) / 4000 - (0.8 + 0.2 / 4)) < 0.03, "eps = 0.2: the best with probability 0.8 + 0.2/4")

# 8.2
Q = np.array([[0.0, 0.0], [1.0, 3.0]])
check(np.isclose(C.target("sarsa", Q, 1, 0, 0.1, False, 0.9), 0.9), "SARSA: gamma Q(s2, a2)")
check(np.isclose(C.target("q", Q, 1, 0, 0.1, False, 0.9), 2.7), "Q-learning: gamma max Q(s2, .)")
check(np.isclose(C.target("expected", Q, 1, 0, 0.2, False, 1.0), 0.1 * 1 + 0.9 * 3), "expected SARSA: 0.1, 0.9")
check(C.target("q", Q, 1, 0, 0.1, True, 0.9) == 0.0, "nothing after a terminal state")
Q3 = np.array([[2.0, 2.0, 0.0]])
check(np.isclose(C.target("expected", Q3, 0, 0, 0.3, False, 1.0), (0.1 + 0.35) * 2 * 2), "ties share 1 - eps")

# 8.3
cliff = gym.make("CliffWalking-v1")
Qs, ss = C.learn(cliff, "sarsa", 300, 0.5, 0.1, seed=0)
Qq, sq = C.learn(cliff, "q", 300, 0.5, 0.1, seed=0)
check(ss.shape == (300,) and ss.max() <= -13, "a return of -13 at best: the shortest path is 13 steps")
check(ss[-100:].mean() > sq[-100:].mean(), "online, SARSA does better than Q-learning (Example 6.6)")
short = gym.make("CliffWalking-v1", max_episode_steps=100)
check(C.greedy_return(short, Qq, 1, 0) == -13, "Q-learning's greedy policy: the 13-step path by the cliff")
check(-25 <= C.greedy_return(short, Qs, 1, 0) < -13, "SARSA's greedy policy: a longer, safer path")
Qa, sa = C.learn(cliff, "q", 30, 0.5, 0.1, seed=4)
Qb, sb = C.learn(cliff, "q", 30, 0.5, 0.1, seed=4)
check(np.array_equal(Qa, Qb) and np.array_equal(sa, sb), "the same seed, the same run")

# 8.4
mb = C.MaxBias()
L_q = np.mean([C.q_maxbias(mb, 100, 0.1, 0.1, r)[1] for r in range(300)], axis=0)
L_d = np.mean([C.double_q(mb, 100, 0.1, 0.1, r)[1] for r in range(300)], axis=0)
check(L_q[5:30].mean() > 0.5, "Q-learning goes left from A more than half the time early on (%.2f)" % L_q[5:30].mean())
check(L_d[5:30].mean() < 0.4 and L_d[60:].mean() < 0.15, "double Q-learning soon prefers right")
Qd, _ = C.double_q(mb, 50, 0.1, 0.1, 3)
check(len(Qd) == 2 and Qd[0].shape == (2,) and Qd[1].shape == (10,), "Q1 + Q2 for A and B")
report("test_control")
