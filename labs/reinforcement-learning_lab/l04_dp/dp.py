"""dp.py (Lab 4): dynamic programming: policy evaluation by sweeps, policy improvement, policy iteration and value
iteration, on Sutton and Barto's small gridworld, FrozenLake (from its own model) and the canteen.

Every function works on a model as arrays (envs.model): T (nS, nA, nS), the probabilities of moving to s2 and going on
(a step that ends the episode adds to R only), and R (nS, nA), the expected rewards. A policy pi is an array (nS, nA)
of probabilities; a deterministic policy has a single 1 in each row.

    corner_grid()                      the model P of Sutton and Barto's Example 4.1: a 4 x 4 grid whose two shaded
                                       corners end the episode, reward -1 on every step                     (given)
    solve(T, R, pi, gamma)             v_pi by a linear solve (Lab 3)                                        (given)
    evaluate(T, R, pi, gamma, theta=1e-10, in_place=False, max_sweeps=100_000)
                                       iterative policy evaluation: sweeps until the largest change of a sweep is
                                       below theta; returns (v, sweeps)
    improve(T, R, v, gamma, old=None)  the greedy policy for v (the first of actions tied within rounding);
                                       where old's action is among the best, keep it
    policy_iteration(T, R, gamma)      evaluate exactly, improve, until the policy is stable; returns (pi, v, iterations)
    value_iteration(T, R, gamma, theta=1e-10)   v <- max_a (R + gamma T v) until the largest change is below theta;
                                       returns (v, the greedy policy, the list of the largest changes, one per sweep)
    reorder_rule(actions)              for the canteen: if ordering is "when s or fewer are left, order up to S",
                                       returns (s, S); otherwise None
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from envs import model  # noqa: E402,F401


def corner_grid():
    """states 0..15 row by row; 0 and 15 end the episode; actions 0 left, 1 down, 2 right, 3 up; -1 a step"""
    P = {}
    for s in range(16):
        P[s] = {}
        for a, (dr, dc) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            if s in (0, 15):
                P[s][a] = [(1.0, s, 0.0, True)]
                continue
            r, c = divmod(s, 4)
            r2, c2 = r + dr, c + dc
            s2 = r2 * 4 + c2 if 0 <= r2 < 4 and 0 <= c2 < 4 else s
            P[s][a] = [(1.0, s2, -1.0, s2 in (0, 15))]
    return P


def solve(T, R, pi, gamma):
    T_pi = np.einsum("sa,sat->st", pi, T)
    return np.linalg.solve(np.eye(len(T)) - gamma * T_pi, (pi * R).sum(axis=1))


def evaluate(T, R, pi, gamma, theta=1e-10, in_place=False, max_sweeps=100_000):
    # TODO 4.1: Iterative policy evaluation
    raise NotImplementedError("TODO 4.1")


def improve(T, R, v, gamma, old=None):
    # TODO 4.2: Policy improvement
    raise NotImplementedError("TODO 4.2")


def policy_iteration(T, R, gamma):
    nS, nA = R.shape
    pi = np.zeros((nS, nA))
    pi[:, 0] = 1.0                                   # start: action 0 everywhere
    # TODO 4.3: Policy iteration
    raise NotImplementedError("TODO 4.3")


def value_iteration(T, R, gamma, theta=1e-10):
    # TODO 4.4: Value iteration
    raise NotImplementedError("TODO 4.4")


def reorder_rule(actions):
    """actions[x] = packets ordered with x left. (s, S) when actions[x] = S - x for x <= s and 0 for x > s, with
    s >= 0 and S > s; None otherwise"""
    # TODO 4.5: Reading the shape of the canteen's policy
    raise NotImplementedError("TODO 4.5")
