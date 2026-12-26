"""mdp.py (Lab 3): Markov decision processes in code, as Gymnasium environments and as arrays.

Two environments:
    GridWorld   Sutton and Barto's 5 x 5 gridworld (Example 3.5): from A every action earns +10 and jumps to A',
                from B every action earns +5 and jumps to B'; an action that would leave the grid earns -1 and
                leaves the agent where it is; every other move earns 0. A continuing task: no state ends it.
    Canteen     the canteen's snack shelf: each evening the manager orders packets that arrive by the morning;
                during the day students ask for a Poisson number of packets; unmet demand is lost.

    GridWorld()                       a Gymnasium environment; states 0..24 (row * 5 + column), actions
                                      0 left, 1 down, 2 right, 3 up (FrozenLake's order)
        .move(s, a)                       the next state and the reward of action a in state s
        .P                                the model, as Gymnasium's toy-text environments give it:
                                          P[s][a] = [(probability, next state, reward, terminated), ...]  (given)
    model(P, nS, nA)                  the arrays T (nS, nA, nS) and R (nS, nA): T[s, a, s2] is the probability of
                                      moving to s2 and going on (a step that ends the episode adds to R only),
                                      R[s, a] the expected reward
    evaluate(T, R, pi, gamma)         v_pi, by solving the Bellman equations (I - gamma T_pi) v = r_pi
    q_from_v(T, R, v, gamma)          q(s, a) = R[s, a] + gamma sum_s2 T[s, a, s2] v(s2)
    greedy(q)                         the deterministic policy that takes argmax_a q(s, a), as an array (nS, nA)
    optimality_gap(T, R, v, gamma)    max over s of |max_a q(s, a) - v(s)|: 0 exactly when v is optimal
    Canteen(cap=20, mean_demand=6.0, price=25, cost=15, fee=40, hold=2)   a Gymnasium environment; state: the
                                      packets left at closing time (0..cap); action: the packets ordered (0..cap)
        .outcome(s, a, d)                 the next state, the reward and the packets sold, if the demand is d
        .P                                the model, built from outcome and the demand probabilities
    discounted_return(rewards, gamma) r_0 + gamma r_1 + gamma^2 r_2 + ...
    rollout_value(env, policy, gamma, episodes, seed, tail=None)   the average discounted return of episodes
                                      from env.reset(seed=seed + i); with tail, a truncated episode adds
                                      gamma^T tail[s_T], the value of the state where it was cut off
    register()                        gymnasium.make("CourseGrid-v0") (100 steps) and "Canteen-v0" (90 days)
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
        # TODO 3.1: The gridworld's dynamics
        raise NotImplementedError("TODO 3.1")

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
    # TODO 3.2: The model as arrays
    raise NotImplementedError("TODO 3.2")


def evaluate(T, R, pi, gamma):
    """v_pi (nS,) for a policy pi (nS, nA) of probabilities"""
    # TODO 3.3: Policy evaluation by a linear solve
    raise NotImplementedError("TODO 3.3")


def q_from_v(T, R, v, gamma):
    # TODO 3.4: Action values from state values
    raise NotImplementedError("TODO 3.4")


def greedy(q):
    """a deterministic policy (nS, nA): 1 on the first action of largest value in each state"""
    pi = np.zeros_like(q)
    pi[np.arange(len(q)), q.argmax(axis=1)] = 1.0
    return pi


def optimality_gap(T, R, v, gamma):
    # TODO 3.5: The Bellman optimality check
    raise NotImplementedError("TODO 3.5")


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
        # TODO 3.6: The canteen's day
        raise NotImplementedError("TODO 3.6")

    @property
    def P(self):
        # TODO 3.7: The canteen's model
        raise NotImplementedError("TODO 3.7")

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.s = int((options or {}).get("stock", self.start))
        return self.s, {}

    def step(self, a):
        d = int(self.np_random.poisson(self.mean))
        self.s, r, sold = self.outcome(self.s, int(a), d)
        return self.s, r, False, False, {"demand": d, "sold": sold}


def discounted_return(rewards, gamma):
    # TODO 3.8a: The discounted return
    raise NotImplementedError("TODO 3.8a")


def rollout_value(env, policy, gamma, episodes, seed, tail=None):
    """the mean discounted return of `episodes` episodes; policy(s) -> action"""
    total = 0.0
    for i in range(episodes):
        s, _ = env.reset(seed=seed + i)
        rewards = []
        while True:
            s, r, terminated, truncated, _ = env.step(policy(s))
            rewards.append(r)
            if terminated or truncated:
                break
        # TODO 3.8b: The value of a policy by rollouts, with episodes cut off
        raise NotImplementedError("TODO 3.8b")
        total += g
    return total / episodes


def register():
    if "CourseGrid-v0" not in gym.registry:
        gym.register("CourseGrid-v0", entry_point=GridWorld, max_episode_steps=100)
        gym.register("Canteen-v0", entry_point=Canteen, max_episode_steps=90)
