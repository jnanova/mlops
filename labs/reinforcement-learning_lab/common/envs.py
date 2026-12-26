"""envs.py: the course's own environments, complete, for Lab 4 onwards (Lab 3 has you write the first two), and
the model of a toy-text environment as arrays.

    GridWorld()          Sutton and Barto's 5 x 5 gridworld (Example 3.5); .P is its model
    Canteen(...)         the canteen's snack shelf (Lab 3): state = packets left at closing time, action = packets
                         ordered; .P is its model, .demand_probs the probabilities of the day's demand
    model(P, nS, nA)     T (nS, nA, nS) and R (nS, nA) from a model P[s][a] = [(p, s2, r, terminated), ...]; a step
                         that ends the episode adds its reward to R and nothing to T
    register()           "CourseGrid-v0" (100 steps) and "Canteen-v0" (90 days) for gymnasium.make
"""
import math

import gymnasium as gym
import numpy as np
from gymnasium import spaces

LEFT, DOWN, RIGHT, UP = 0, 1, 2, 3
MOVES = {LEFT: (0, -1), DOWN: (1, 0), RIGHT: (0, 1), UP: (-1, 0)}
ARROWS = {LEFT: "\u2190", DOWN: "\u2193", RIGHT: "\u2192", UP: "\u2191"}


class GridWorld(gym.Env):
    metadata = {"render_modes": ["ansi"], "render_fps": 4}
    N = 5
    A, A2, B, B2 = 1, 21, 3, 13                 # A = (0, 1) -> A' = (4, 1); B = (0, 3) -> B' = (2, 3)

    def __init__(self, render_mode=None):
        self.observation_space = spaces.Discrete(self.N * self.N)
        self.action_space = spaces.Discrete(4)
        self.render_mode = render_mode
        self.s = 0

    def move(self, s, a):
        """(next state, reward) of action a in state s"""
        if s == self.A:
            return self.A2, 10.0
        if s == self.B:
            return self.B2, 5.0
        row, col = divmod(s, self.N)
        dr, dc = MOVES[a]
        r2, c2 = row + dr, col + dc
        if not (0 <= r2 < self.N and 0 <= c2 < self.N):
            return s, -1.0
        return r2 * self.N + c2, 0.0

    @property
    def P(self):
        return {s: {a: [(1.0, *self.move(s, a), False)] for a in range(4)} for s in range(self.N * self.N)}

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.s = int(self.np_random.integers(self.N * self.N))         # a continuing task: start anywhere
        return self.s, {}

    def step(self, a):
        self.s, r = self.move(self.s, int(a))
        return self.s, r, False, False, {}

    def render(self):
        rows = []
        for i in range(self.N):
            rows.append(" ".join("@" if i * self.N + j == self.s else "AB"[[self.A, self.B].index(i * self.N + j)]
                                 if i * self.N + j in (self.A, self.B) else "." for j in range(self.N)))
        return "\n".join(rows)


def model(P, nS, nA):
    """T (nS, nA, nS) and R (nS, nA) from a toy-text model P"""
    T = np.zeros((nS, nA, nS))
    R = np.zeros((nS, nA))
    for s in range(nS):
        for a in range(nA):
            for p, s2, r, done in P[s][a]:
                R[s, a] += p * r
                if not done:
                    T[s, a, s2] += p
    return T, R


class Canteen(gym.Env):
    """Each evening: s packets are left at closing time; the manager orders a packets (only those that fit on the
    shelf, cap - s at most, are delivered and paid for); y = min(s + a, cap) packets are on the shelf in the morning;
    the day's demand d is Poisson(mean_demand); min(y, d) packets are sold; the rest of the demand is lost. Reward of
    the day: price per packet sold, minus cost per packet delivered, minus fee if any packet is delivered, minus
    hold per packet left at the next closing time."""
    metadata = {"render_modes": [], "render_fps": 4}

    def __init__(self, cap=20, mean_demand=6.0, price=25, cost=15, fee=40, hold=2, start=0, render_mode=None):
        self.cap, self.mean, self.start = cap, mean_demand, start
        self.price, self.cost, self.fee, self.hold = price, cost, fee, hold
        self.observation_space = spaces.Discrete(cap + 1)
        self.action_space = spaces.Discrete(cap + 1)
        self.render_mode = render_mode
        # P(d) for d = 0..cap-1, and P(d >= cap) at d = cap: a demand of cap or more empties any shelf
        pmf = [math.exp(-mean_demand) * mean_demand ** d / math.factorial(d) for d in range(cap)]
        self.demand_probs = np.array(pmf + [1.0 - sum(pmf)])
        self.s = start

    def outcome(self, s, a, d):
        """(next state, reward, packets sold) when a packets are ordered with s left and the demand is d"""
        y = min(s + a, self.cap)
        delivered = y - s
        sold = min(y, d)
        s2 = y - sold
        r = self.price * sold - self.cost * delivered - (self.fee if delivered > 0 else 0) - self.hold * s2
        return s2, float(r), sold

    @property
    def P(self):
        P = {}
        for s in range(self.cap + 1):
            P[s] = {}
            for a in range(self.cap + 1):
                P[s][a] = []
                for d, p in enumerate(self.demand_probs):
                    s2, r, _ = self.outcome(s, a, d)
                    P[s][a].append((float(p), s2, r, False))
        return P

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.s = int((options or {}).get("stock", self.start))
        return self.s, {}

    def step(self, a):
        d = int(self.np_random.poisson(self.mean))
        self.s, r, sold = self.outcome(self.s, int(a), d)
        return self.s, r, False, False, {"demand": d, "sold": sold}


def register():
    if "CourseGrid-v0" not in gym.registry:
        gym.register("CourseGrid-v0", entry_point=GridWorld, max_episode_steps=100)
        gym.register("Canteen-v0", entry_point=Canteen, max_episode_steps=90)
