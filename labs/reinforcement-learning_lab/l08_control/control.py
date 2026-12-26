"""control.py (Lab 8): temporal-difference control with a table of action values: SARSA, Q-learning and expected
SARSA on CliffWalking-v1 (Sutton and Barto, Example 6.6) and Taxi-v4; maximisation bias and double Q-learning
(Example 6.7).

    eps_greedy(q, eps, rng)            an action: with probability eps a random one, else one of the largest q
                                       (ties broken at random)
    learn(env, method, episodes, alpha, eps, gamma=1.0, seed=0)   one run of "sarsa", "q" or "expected"; returns
                                       (Q, the sum of rewards of each episode)
    target(method, Q, s2, a2, eps, terminated, gamma)   the bootstrap target's second part: gamma times
                                       Q[s2, a2] (SARSA), max_a Q[s2, a] (Q-learning) or the expected value of
                                       Q[s2, .] under the eps-greedy policy (expected SARSA); 0 if s2 is terminal
    MaxBias(n_b=10)                    Example 6.7: from A, "right" ends the episode (reward 0) and "left" goes to B;
                                       every one of B's n_b actions ends it with a reward drawn from N(-0.1, 1)
                                       (given)
    double_q(env, episodes, alpha, eps, seed)   double Q-learning; returns (Q1 + Q2, the actions taken in A)
    q_maxbias(env, episodes, alpha, eps, seed)  Q-learning on the same; (Q, the actions taken in A)         (given)
    greedy_return(env, Q, episodes, seed)       the average return of the greedy policy of Q            (given)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402


def eps_greedy(q, eps, rng):
    # TODO 8.1: The epsilon-greedy choice
    raise NotImplementedError("TODO 8.1")


def target(method, Q, s2, a2, eps, terminated, gamma):
    # TODO 8.2: Three targets
    raise NotImplementedError("TODO 8.2")


def learn(env, method, episodes, alpha, eps, gamma=1.0, seed=0):
    rng = rl.rng(seed)
    Q = np.zeros((env.observation_space.n, env.action_space.n))
    sums = np.zeros(episodes)
    s, _ = env.reset(seed=seed)
    for i in range(episodes):
        if i:
            s, _ = env.reset()
        # TODO 8.3: The control loop
        raise NotImplementedError("TODO 8.3")
    return Q, sums


class MaxBias:
    """states: 0 = A, 1 = B; A's actions: 0 left (to B), 1 right (end, reward 0); B's actions 0..n_b-1 (end)"""

    def __init__(self, n_b=10):
        self.n_b = n_b
        self.rng = rl.rng(0)
        self.s = 0

    def reset(self, seed=None):
        if seed is not None:
            self.rng = rl.rng(seed)
        self.s = 0
        return 0

    def actions(self, s):
        return 2 if s == 0 else self.n_b

    def step(self, a):
        """(next state, reward, terminated)"""
        if self.s == 0:
            if a == 1:
                return 0, 0.0, True
            self.s = 1
            return 1, 0.0, False
        return 1, float(self.rng.normal(-0.1, 1.0)), True


def q_maxbias(env, episodes, alpha, eps, seed):
    rng = rl.rng(seed)
    Q = [np.zeros(2), np.zeros(env.n_b)]
    left = np.zeros(episodes, bool)
    env.reset(seed=seed + 1)
    for i in range(episodes):
        s = env.reset()
        while True:
            a = eps_greedy(Q[s], eps, rng)
            if s == 0:
                left[i] = a == 0
            s2, r, done = env.step(a)
            Q[s][a] += alpha * (r + (0.0 if done else Q[s2].max()) - Q[s][a])
            if done:
                break
            s = s2
    return Q, left


def double_q(env, episodes, alpha, eps, seed):
    rng = rl.rng(seed)
    Q1 = [np.zeros(2), np.zeros(env.n_b)]
    Q2 = [np.zeros(2), np.zeros(env.n_b)]
    left = np.zeros(episodes, bool)
    env.reset(seed=seed + 1)
    for i in range(episodes):
        s = env.reset()
        while True:
            # TODO 8.4: Double Q-learning
            raise NotImplementedError("TODO 8.4")
            if done:
                break
            s = s2
    return [Q1[0] + Q2[0], Q1[1] + Q2[1]], left


def greedy_return(env, Q, episodes, seed):
    total = 0.0
    for i in range(episodes):
        s, _ = env.reset(seed=seed + i)
        while True:
            s, r, terminated, truncated, _ = env.step(int(Q[s].argmax()))
            total += r
            if terminated or truncated:
                break
    return total / episodes
