"""Tests of mdp.py (Lab 3). Run: make test (or python3 test_mdp.py)."""
import os
import sys
import warnings

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
from gymnasium.utils.env_checker import check_env  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import mdp  # noqa: E402

# 3.1
g = mdp.GridWorld()
check_eq(g.move(1, mdp.LEFT), (21, 10.0), "from A, any action")
check_eq(g.move(3, mdp.DOWN), (13, 5.0), "from B, any action")
check_eq(g.move(0, mdp.UP), (0, -1.0), "off the grid at the top left")
check_eq(g.move(24, mdp.RIGHT), (24, -1.0), "off the grid at the bottom right")
check_eq(g.move(12, mdp.DOWN), (17, 0.0), "an ordinary move down")
check_eq(g.move(12, mdp.LEFT), (11, 0.0), "an ordinary move left")
mdp.register()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    env = gym.make("CourseGrid-v0")
    check_env(env.unwrapped)                       # raises if the environment breaks Gymnasium's rules
s, _ = env.reset(seed=3)
env.action_space.seed(3)
steps, trunc, ended = 0, False, False
while not trunc:
    s, r, term, trunc, _ = env.step(env.action_space.sample())
    steps += 1
    ended = ended or term
check(not ended, "the gridworld never terminates")
check_eq(steps, 100, "steps before the time limit cuts the episode")

# 3.2
T, R = mdp.model(g.P, 25, 4)
check_eq((T.shape, R.shape), ((25, 4, 25), (25, 4)), "shapes of T and R")
check(np.allclose(T.sum(axis=2), 1.0), "every row of the gridworld's T sums to 1")
check(R[1].tolist() == [10.0] * 4 and R[0, mdp.UP] == -1 and T[1, 0, 21] == 1.0, "A's rewards and jump")
P = {0: {0: [(0.5, 1, 1.0, False), (0.5, 1, 3.0, True)]}, 1: {0: [(1.0, 1, 0.0, True)]}}
T2, R2 = mdp.model(P, 2, 1)
check(np.allclose(T2[0, 0], [0, 0.5]) and np.isclose(R2[0, 0], 2.0) and T2[1, 0].sum() == 0,
      "an ending step adds its reward to R and nothing to T; duplicates add up")

# 3.3
pi = np.full((25, 4), 0.25)
v = mdp.evaluate(T, R, pi, 0.9)
book = [3.3, 8.8, 4.4, 5.3, 1.5, 1.5, 3.0, 2.3, 1.9, 0.5, 0.1, 0.7, 0.7, 0.4, -0.4,
        -1.0, -0.4, -0.4, -0.6, -1.2, -1.9, -1.3, -1.2, -1.4, -2.0]
check(np.allclose(np.round(v, 1), book), "the random policy's values are those of Sutton and Barto's Figure 3.2")
check(np.allclose(v, R.mean(axis=1) + 0.9 * T.mean(axis=1) @ v), "v satisfies the Bellman equation")
check(np.isclose(mdp.evaluate(T, R, pi, 0.0)[0], -0.5), "gamma = 0: the expected reward of one step")

# 3.4, 3.5
q = mdp.q_from_v(T, R, v, 0.9)
check_eq(q.shape, (25, 4), "shape of q")
check(np.allclose((pi * q).sum(axis=1), v), "v_pi(s) = sum_a pi(a|s) q_pi(s, a)")
check(np.isclose(q[1, 3], 10 + 0.9 * v[21]), "q(A, up) = 10 + gamma v(A')")
star = [22.0, 24.4, 22.0, 19.4, 17.5, 19.8, 22.0, 19.8, 17.8, 16.0, 17.8, 19.8, 17.8, 16.0, 14.4,
        16.0, 17.8, 16.0, 14.4, 13.0, 14.4, 16.0, 14.4, 13.0, 11.7]
pi_star = mdp.greedy(mdp.q_from_v(T, R, np.array(star), 0.9))
v_star = mdp.evaluate(T, R, pi_star, 0.9)
check(mdp.optimality_gap(T, R, v_star, 0.9) < 1e-9, "the greedy policy of the book's v* is optimal")
check(np.allclose(np.round(v_star, 1), star), "and its exact values round to the book's Figure 3.5")
check(mdp.optimality_gap(T, R, v, 0.9) > 1, "the random policy is far from optimal")

# 3.6
c = mdp.Canteen()
check_eq(c.outcome(5, 3, 4), (4, 25 * 4 - 15 * 3 - 40 - 2 * 4, 4), "8 on the shelf, 4 asked for")
check_eq(c.outcome(18, 10, 30), (0, 25 * 20 - 15 * 2 - 40, 20), "only 2 fit; demand beyond the shelf is lost")
check_eq(c.outcome(6, 0, 2), (4, 25 * 2 - 2 * 4, 2), "no order, no fee")
check_eq(c.outcome(20, 7, 0), (20, -40.0, 0), "a full shelf: nothing delivered, nothing paid")

# 3.7
Tc, Rc = mdp.model(c.P, 21, 21)
check(np.allclose(Tc.sum(axis=2), 1.0), "every row of the canteen's T sums to 1")
check(np.isclose(Rc[0, 0], 0.0) and np.isclose(Tc[0, 0, 0], 1.0), "empty shelf, no order: nothing happens")
mean_sold = sum(p * min(10, d) for d, p in enumerate(c.demand_probs))
check(np.isclose(Rc[0, 10], 25 * mean_sold - 150 - 40 - 2 * (10 - mean_sold)), "R(0, 10) by the expected sales")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    check_env(mdp.Canteen())
ce = mdp.Canteen()
rs = []
for i in range(4000):
    ce.reset(seed=100 + i, options={"stock": 3})
    rs.append(ce.step(5)[1])
check(abs(np.mean(rs) - Rc[3, 5]) < 4 * np.std(rs) / np.sqrt(len(rs)), "simulated days agree with R(3, 5)")

# 3.8
check(np.isclose(mdp.discounted_return([1.0, 2.0, 4.0], 0.5), 3.0), "1 + 0.5 * 2 + 0.25 * 4")
check_eq(mdp.discounted_return([], 0.9), 0.0, "an empty episode returns 0")
up_to = lambda s: 17 - s if s <= 2 else 0     # noqa: E731
pi_c = np.zeros((21, 21))
pi_c[np.arange(21), [up_to(s) for s in range(21)]] = 1
vc = mdp.evaluate(Tc, Rc, pi_c, 0.95)
envc = gym.make("Canteen-v0", max_episode_steps=40)
no_tail = mdp.rollout_value(envc, up_to, 0.95, 300, seed=0)
with_tail = mdp.rollout_value(envc, up_to, 0.95, 300, seed=0, tail=vc)
check(no_tail < 0.92 * vc[0], "cut off after 40 days, the plain returns fall short of v(0)")
check(abs(with_tail - vc[0]) < 0.03 * abs(vc[0]), "with the tail value they agree with v(0)")
check(np.isclose(mdp.rollout_value(envc, up_to, 0.95, 5, seed=7),
                 mdp.rollout_value(envc, up_to, 0.95, 5, seed=7)), "the same seeds, the same estimate")
report("test_mdp")
