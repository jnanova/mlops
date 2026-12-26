"""offpolicy.py (Lab 6): off-policy evaluation by importance sampling: the value of one blackjack state from games
played at random (Sutton and Barto, Example 5.4), the loop whose ordinary importance-sampling estimate has infinite
variance (Example 5.5), per-decision importance sampling on the canteen, and a bootstrap interval.

    deal(env, player, show)            puts a reset blackjack env in a chosen state: the player holds the cards in
                                       `player`, the dealer shows `show` and holds a random second card        (given)
    TARGET_BJ                          the target policy of Example 5.4: stick on 20 or 21, as (32, 11, 2)    (given)
    blackjack_logs(env, n, seed)       n games from (13, 2, usable ace) with the behaviour policy "hit or stick at
                                       random": the return G and the importance ratio rho of each game
    running_is(G, rho)                 the ordinary and the weighted importance-sampling estimates after 1, 2, ...,
                                       n episodes (two arrays of n)
    loop_logs(n, rng)                  Example 5.5: n episodes of the one-state loop under the behaviour policy
                                       (left or right with probability 1/2), for the target "always left": (G, rho)
    canteen_logs(env, target, eps, days, n, seed)   n episodes of `days` days in which the manager follows the
                                       target policy with probability 1 - eps and otherwise orders a uniformly random
                                       number of packets: the rewards (n, days) and the ratios pi/b of each day
    ordinary_is(R, W, gamma)           per episode: (product of all the ratios) x (discounted return)
    per_decision_is(R, W, gamma)       per episode: sum over t of gamma^t (product of the ratios up to t) r_t
    wis_interval(G, rho, n_boot=2000, level=0.95, seed=0)   the weighted estimate and a percentile-bootstrap
                                       interval, resampling whole episodes
"""
import os
import sys

import gymnasium as gym
import numpy as np
from gymnasium.envs.toy_text.blackjack import draw_card

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402

TARGET_BJ = np.ones((32, 11, 2), dtype=int)
TARGET_BJ[20:] = 0                                   # 0 sticks, 1 hits


def make_blackjack():
    return gym.make("Blackjack-v1", sab=True)


def deal(env, player, show):
    u = env.unwrapped
    u.player = list(player)
    u.dealer = [show, draw_card(u.np_random)]
    return u._get_obs()


def blackjack_logs(env, n, seed):
    rng = rl.rng(seed)
    env.reset(seed=seed)
    G = np.zeros(n)
    rho = np.zeros(n)
    for i in range(n):
        env.reset()
        state = deal(env, [1, 2], 2)                # an ace and a 2: sum 13 with a usable ace; the dealer shows 2
        # TODO 6.1: Logs of a random player, and their importance ratios
        raise NotImplementedError("TODO 6.1")
    return G, rho


def running_is(G, rho):
    # TODO 6.2: Ordinary and weighted importance sampling
    raise NotImplementedError("TODO 6.2")


def loop_logs(n, rng):
    """Each step: right (b = 1/2) ends the episode with reward 0; left (b = 1/2) ends it with reward +1 with
    probability 0.1, else returns to the state. The target policy always goes left."""
    # TODO 6.3: The loop with infinite variance
    raise NotImplementedError("TODO 6.3")


def canteen_logs(env, target, eps, days, n, seed):
    """target: an array of the packets ordered for each stock level (a deterministic policy)"""
    rng = rl.rng(seed)
    nA = env.action_space.n
    R = np.zeros((n, days))
    W = np.zeros((n, days))
    for i in range(n):
        s, _ = env.reset(seed=seed + i)
        for t in range(days):
            # TODO 6.4a: The canteen's logs
            raise NotImplementedError("TODO 6.4a")
    return R, W


def ordinary_is(R, W, gamma):
    # TODO 6.4b: Ordinary importance sampling over days
    raise NotImplementedError("TODO 6.4b")


def per_decision_is(R, W, gamma):
    # TODO 6.4c: Per-decision importance sampling
    raise NotImplementedError("TODO 6.4c")


def wis_interval(G, rho, n_boot=2000, level=0.95, seed=0):
    # TODO 6.5: A bootstrap interval for the weighted estimate
    raise NotImplementedError("TODO 6.5")
