"""lfa.py (Lab 10): linear function approximation: state aggregation on the 1,000-state random walk (Sutton and
Barto, Example 9.1), tile coding and semi-gradient SARSA on MountainCar-v0 (Example 10.1), and Baird's
counterexample (Example 11.1), where off-policy semi-gradient TD diverges and TDC does not.

    walk_episodes(count, seed)          episodes of the 1,000-state walk: each a pair (states visited, final reward);
                                        states 1..1000, start 500, jumps of 1 to 100 either way, -1 off the left
                                        end, +1 off the right                                               (given)
    walk_true_values()                  the exact values of the walk's states 1..1000 (a linear solve)       (given)
    gradient_mc(eps, groups, alpha)     gradient Monte Carlo with state aggregation; returns w (groups,)
    semi_td(eps, groups, alpha)         semi-gradient TD(0) with state aggregation; returns w
    TileCoder(lows, highs, tiles=8, tilings=8)   .indices(x): the active tile of each tiling, as indices into one
                                        weight vector of .size entries
    sarsa_mountain(env, episodes, alpha, coder, seed=0)   semi-gradient SARSA, eps = 0 (zero weights are
                                        optimistic); returns (steps per episode, w (3, size))
    baird(steps, alpha, beta=None, seed=0)   off-policy semi-gradient TD(0) (beta None) or TDC on Baird's
                                        counterexample; returns the weights after each step (steps + 1, 8)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402

N, START, JUMP = 1000, 500, 100


def walk_episodes(count, seed):
    rng = rl.rng(seed)
    out = []
    for _ in range(count):
        parts, s = [], START
        while True:                                  # draw 256 jumps at a time; keep those before the exit
            jumps = rng.integers(1, JUMP + 1, size=256) * rng.choice((-1, 1), size=256)
            path = s + np.cumsum(jumps)
            out_at = np.flatnonzero((path < 1) | (path > N))
            if len(out_at):
                k = out_at[0]
                parts.append(np.concatenate(([s], path[:k])))
                out.append((np.concatenate(parts), -1.0 if path[k] < 1 else 1.0))
                break
            parts.append(np.concatenate(([s], path[:-1])))
            s = int(path[-1])
    return out


def walk_true_values():
    P = np.zeros((N, N))
    r = np.zeros(N)
    for s in range(1, N + 1):
        for d in range(1, JUMP + 1):
            for sign in (1, -1):
                s2 = s + sign * d
                if s2 < 1:
                    r[s - 1] -= 1 / (2 * JUMP)
                elif s2 > N:
                    r[s - 1] += 1 / (2 * JUMP)
                else:
                    P[s - 1, s2 - 1] += 1 / (2 * JUMP)
    return np.linalg.solve(np.eye(N) - P, r)


def _group(s, groups):
    return (s - 1) * groups // N


def gradient_mc(eps, groups, alpha):
    w = np.zeros(groups)
    # TODO 10.1: Gradient Monte Carlo with state aggregation
    raise NotImplementedError("TODO 10.1")
    return w


def semi_td(eps, groups, alpha):
    w = np.zeros(groups)
    # TODO 10.2: Semi-gradient TD(0)
    raise NotImplementedError("TODO 10.2")
    return w


class TileCoder:
    """tilings grids of tiles x tiles x ... over the box [lows, highs]; tiling i is shifted by i (2d + 1) / tilings
    of a tile width in dimension d (asymmetric offsets, Sutton and Barto, Section 9.5.4)"""

    def __init__(self, lows, highs, tiles=8, tilings=8):
        self.lows, self.highs = np.asarray(lows, float), np.asarray(highs, float)
        self.tiles, self.tilings = tiles, tilings
        self.dims = len(self.lows)
        self.per = (tiles + 1) ** self.dims            # one extra tile per dimension: the shifted grids overhang
        self.size = tilings * self.per
        self.width = (self.highs - self.lows) / tiles
        self.offsets = np.array([[i * (2 * d + 1) / tilings % 1.0 for d in range(self.dims)]
                                 for i in range(tilings)]) * self.width

    def indices(self, x):
        # TODO 10.3: Tile coding
        raise NotImplementedError("TODO 10.3")


def sarsa_mountain(env, episodes, alpha, coder, seed=0):
    """alpha is the step size of one tiling: each weight moves by alpha / tilings"""
    w = np.zeros((env.action_space.n, coder.size))
    steps = np.zeros(episodes, dtype=int)
    rng = rl.rng(seed)
    step = alpha / coder.tilings
    obs, _ = env.reset(seed=seed)
    for i in range(episodes):
        if i:
            obs, _ = env.reset()
        # TODO 10.4: Semi-gradient SARSA with tile coding
        raise NotImplementedError("TODO 10.4")
    return steps, w


# Baird's counterexample: 7 states; state i < 6 has value 2 w_i + w_7, state 6 has w_6 + 2 w_7 (0-based weights
# w_0..w_7); "dashed" goes to one of states 0-5 at random, "solid" to state 6; the behaviour policy takes dashed with
# probability 6/7, the target policy always solid; every reward is 0, gamma = 0.99. True values: 0.
X_BAIRD = np.zeros((7, 8))
for _i in range(6):
    X_BAIRD[_i, _i], X_BAIRD[_i, 7] = 2.0, 1.0
X_BAIRD[6, 6], X_BAIRD[6, 7] = 1.0, 2.0


def baird(steps, alpha, beta=None, seed=0):
    rng = rl.rng(seed)
    w = np.array([1, 1, 1, 1, 1, 1, 10, 1], dtype=float)
    v = np.zeros(8)                                  # TDC's second set of weights
    hist = [w.copy()]
    s = int(rng.integers(7))
    gamma = 0.99
    for _ in range(steps):
        # TODO 10.5: Baird's counterexample: semi-gradient TD and TDC
        raise NotImplementedError("TODO 10.5")
        hist.append(w.copy())
    return np.array(hist)
