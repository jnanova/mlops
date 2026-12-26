"""td.py (Lab 7): temporal-difference prediction on the random walk (Sutton and Barto, Example 6.2 and Section 7.1):
TD(0) against constant-alpha Monte Carlo, batch updating, n-step TD and TD(lambda) with eligibility traces.

The walk: states 0..n-1 in a row (n = 5: A to E; n = 19 in Chapter 7); every episode starts in the middle and moves
left or right with equal probability; stepping off the left end ends it with reward `left` (0, or -1 for 19 states),
off the right end with reward +1; every other step earns 0; gamma = 1.

    RandomWalk(n=5, left=0.0)          a Gymnasium environment; its true values are given by .true_values()  (given)
    episodes(n_states, count, seed, left=0.0)   `count` episodes as lists of (s, r, s2, done); s2 is -1 at the end
                                       (given)
    td0(V, episode, alpha, gamma=1.0)  TD(0) updates along one episode, in place
    mc(V, episode, alpha, gamma=1.0)   constant-alpha Monte Carlo updates for one episode (after it ends), in place
    batch_mc(eps, n)                   where batch Monte Carlo converges: the average return after each state
    batch_td(eps, n)                   where batch TD(0) converges: the values of the maximum-likelihood model
                                       (certainty equivalence)
    nstep(V, episode, n, alpha, gamma=1.0)    n-step TD along one episode, in place
    td_lambda(V, episode, lam, alpha, gamma=1.0)   TD(lambda) with accumulating traces (online), in place
    rms(V, true)                       the root-mean-square error over the states                              (given)
"""
import os
import sys

import gymnasium as gym
import numpy as np
from gymnasium import spaces

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402


class RandomWalk(gym.Env):
    metadata = {"render_modes": [], "render_fps": 4}

    def __init__(self, n=5, left=0.0, render_mode=None):
        self.n, self.left = n, left
        self.observation_space = spaces.Discrete(n)
        self.action_space = spaces.Discrete(1)              # no choice: the walk is a Markov reward process
        self.render_mode = render_mode
        self.s = n // 2

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.s = self.n // 2
        return self.s, {}

    def step(self, a=0):
        s2 = self.s + (1 if self.np_random.random() < 0.5 else -1)
        if s2 < 0:
            self.s = 0
            return 0, self.left, True, False, {}
        if s2 >= self.n:
            self.s = self.n - 1
            return self.n - 1, 1.0, True, False, {}
        self.s = s2
        return s2, 0.0, False, False, {}

    def true_values(self):
        """v(i) = left + (1 - left)(i + 1)/(n + 1): the walk's values for gamma = 1"""
        return self.left + (1.0 - self.left) * np.arange(1, self.n + 1) / (self.n + 1)


def episodes(n_states, count, seed, left=0.0):
    env = RandomWalk(n_states, left)
    out = []
    s, _ = env.reset(seed=seed)
    for i in range(count):
        if i:
            s, _ = env.reset()
        ep = []
        while True:
            s2, r, done, _, _ = env.step(0)
            ep.append((s, r, -1 if done else s2, done))
            s = s2
            if done:
                break
        out.append(ep)
    return out


def rms(V, true):
    return float(np.sqrt(np.mean((np.asarray(V) - true) ** 2)))


def td0(V, episode, alpha, gamma=1.0):
    # TODO 7.1: TD(0)
    raise NotImplementedError("TODO 7.1")


def mc(V, episode, alpha, gamma=1.0):
    # TODO 7.2: Constant-alpha Monte Carlo
    raise NotImplementedError("TODO 7.2")


def batch_mc(eps, n):
    """V(s) = the average of the returns that followed visits to s (every visit), 0 where s was never visited"""
    # TODO 7.3a: Where batch Monte Carlo converges
    raise NotImplementedError("TODO 7.3a")


def batch_td(eps, n):
    """V = r_hat + P_hat V on the visited states, with P_hat and r_hat the counted model; 0 elsewhere"""
    # TODO 7.3b: Where batch TD converges
    raise NotImplementedError("TODO 7.3b")


def nstep(V, episode, n, alpha, gamma=1.0):
    # TODO 7.4: n-step TD
    raise NotImplementedError("TODO 7.4")


def td_lambda(V, episode, lam, alpha, gamma=1.0):
    # TODO 7.5: TD(lambda) with eligibility traces
    raise NotImplementedError("TODO 7.5")
