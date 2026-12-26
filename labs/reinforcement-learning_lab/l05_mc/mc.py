"""mc.py (Lab 5): Monte Carlo methods on blackjack (Gymnasium's Blackjack-v1 with sab=True: Sutton and Barto's
rules, Example 5.1). A state is (player's sum, dealer's showing card, usable ace); action 0 sticks, 1 hits. The
arrays V (32, 11, 2) and Q (32, 11, 2, 2) are indexed by idx(state); a policy is an array (32, 11, 2) of actions.

    make_env()                         Blackjack-v1, Sutton and Barto's rules                                (given)
    idx(state)                         (sum, dealer, int(usable ace)): an index into V, Q or a policy           (given)
    stick_on(n)                        the policy "stick on n or more, else hit"                                (given)
    es_start(env, rng)                 exploring starts: puts env in a random state with sum 12 to 21 and
                                       returns (state, a random first action)                                   (given)
    exact(pol=None)                    from the rules of the game, by dynamic programming over the cards: the exact
                                       values of pol, or (pol None) the optimal values and policy               (given)
    game_value(pol)                    the exact expected reward of one game under pol, from the deal   (given)
    play(env, pol, state, first=None)  one episode from the state env is in; returns (states, actions, rewards)
    mc_predict(env, pol, episodes, seed)          first-visit Monte Carlo prediction of V; returns (V, N)
    mc_es(env, episodes, seed)         Monte Carlo control with exploring starts; returns (Q, policy)
    mc_soft(env, episodes, eps, seed)  on-policy first-visit control with an epsilon-soft policy; (Q, greedy policy)
    outcomes(env, pol, episodes, seed) the rewards of `episodes` games, the i-th dealt by reset(seed=seed + i)
    paired(r1, r2)                     the mean of r1 - r2 and a 95% interval, for two policies on the same deals
"""
import os
import sys
from functools import lru_cache

import gymnasium as gym
import numpy as np
from gymnasium.envs.toy_text.blackjack import draw_card

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402

STICK, HIT = 0, 1


def make_env():
    return gym.make("Blackjack-v1", sab=True)


def idx(state):
    return int(state[0]), int(state[1]), int(state[2])


def stick_on(n):
    pol = np.full((32, 11, 2), HIT)
    pol[n:] = STICK
    return pol


def es_start(env, rng):
    """deals hands to env (already reset once) that give a state drawn uniformly from sums 12-21, showing cards
    1-10 and usable ace yes/no; returns (state, first action)"""
    u = env.unwrapped
    total, show, ace = int(rng.integers(12, 22)), int(rng.integers(1, 11)), int(rng.integers(2))
    if ace:
        u.player = [1, total - 11] if total < 21 else [1, 5, 5]       # 21 with three cards: not a natural
    else:
        u.player = [10, total - 10] if total < 21 else [10, 9, 2]
    u.dealer = [show, draw_card(u.np_random)]
    return (total, show, ace), int(rng.integers(2))


CARD_P = {c: (4 / 13 if c == 10 else 1 / 13) for c in range(1, 11)}     # an infinite deck


@lru_cache(maxsize=None)
def _dealer(total, ace):
    """the dealer's final total from a hard total and whether an ace is held: {17..21 or 22 (bust): probability}"""
    soft = total + 10 if ace and total + 10 <= 21 else total
    if total > 21:
        return {22: 1.0}
    if soft >= 17:
        return {soft: 1.0}
    out = {}
    for c, p in CARD_P.items():
        for k, q in _dealer(total + c, ace or c == 1).items():
            out[k] = out.get(k, 0.0) + p * q
    return out


def _stick(total, show):
    return sum(q * (1.0 if k == 22 or total > k else -1.0 if total < k else 0.0)
               for k, q in _dealer(show, show == 1).items())


def exact(pol=None):
    """(V, policy) for sums 12..21: V[sum, show, ace] exact; with pol None, the optimal V and policy"""
    @lru_cache(maxsize=None)
    def value(hard, ace, show):
        if hard > 21:
            return -1.0
        total = hard + 10 if ace and hard + 10 <= 21 else hard
        usable = int(ace and hard + 10 <= 21)
        s = _stick(total, show)
        h = sum(p * value(hard + c, ace or c == 1, show) for c, p in CARD_P.items())
        if pol is None:
            return max(s, h)
        return s if pol[total, show, usable] == STICK else h

    V = np.zeros((32, 11, 2))
    best = np.full((32, 11, 2), HIT)
    for total in range(12, 22):
        for show in range(1, 11):
            for ace in (0, 1):
                hard = total - 10 if ace else total
                V[total, show, ace] = value(hard, bool(ace), show)
                if pol is None:
                    h = sum(p * value(hard + c, bool(ace) or c == 1, show) for c, p in CARD_P.items())
                    best[total, show, ace] = STICK if _stick(total, show) >= h else HIT
    best[22:] = STICK
    return V, best



def game_value(pol):
    """the exact expected reward of a whole game under pol, from the deal: the player's two cards, the dealer's
    showing card and, for a natural, whether the dealer also has one (a natural wins unless the dealer has one)"""
    @lru_cache(maxsize=None)
    def value(hard, ace, show):
        if hard > 21:
            return -1.0
        total = hard + 10 if ace and hard + 10 <= 21 else hard
        if pol[total, show, int(ace and hard + 10 <= 21)] == STICK:
            return _stick(total, show)
        return sum(p * value(hard + c, ace or c == 1, show) for c, p in CARD_P.items())

    out = 0.0
    for c1, p1 in CARD_P.items():
        for c2, p2 in CARD_P.items():
            for show, p3 in CARD_P.items():
                if {c1, c2} == {1, 10}:                                  # a natural
                    other = {1: 10, 10: 1}.get(show)
                    v = 1.0 - (CARD_P[other] if other else 0.0)          # a draw if the dealer has one too
                else:
                    v = value(c1 + c2, 1 in (c1, c2), show)
                out += p1 * p2 * p3 * v
    return out

def play(env, pol, state, first=None):
    """plays from `state` (env is in it): the first action is `first` if given, then pol's; returns three lists"""
    # TODO 5.1: Playing an episode
    raise NotImplementedError("TODO 5.1")


def mc_predict(env, pol, episodes, seed):
    V = np.zeros((32, 11, 2))
    N = np.zeros((32, 11, 2))
    state, _ = env.reset(seed=seed)
    for i in range(episodes):
        if i:
            state, _ = env.reset()
        # TODO 5.2: First-visit Monte Carlo prediction
        raise NotImplementedError("TODO 5.2")
    return V, N


def mc_es(env, episodes, seed):
    rng = rl.rng(seed)
    Q = np.zeros((32, 11, 2, 2))
    N = np.zeros((32, 11, 2, 2))
    pol = stick_on(20)
    env.reset(seed=seed)
    for _ in range(episodes):
        env.reset()
        state, a0 = es_start(env, rng)
        # TODO 5.3: Monte Carlo control with exploring starts
        raise NotImplementedError("TODO 5.3")
    return Q, pol


def mc_soft(env, episodes, eps, seed):
    rng = rl.rng(seed)
    Q = np.zeros((32, 11, 2, 2))
    N = np.zeros((32, 11, 2, 2))
    state, _ = env.reset(seed=seed)
    for i in range(episodes):
        if i:
            state, _ = env.reset()
        # TODO 5.4: On-policy control with an epsilon-soft policy
        raise NotImplementedError("TODO 5.4")
    return Q, Q.argmax(axis=3)


def outcomes(env, pol, episodes, seed):
    # TODO 5.5a: Outcomes on the same deals
    raise NotImplementedError("TODO 5.5a")


def paired(r1, r2):
    # TODO 5.5b: Comparing two policies in pairs
    raise NotImplementedError("TODO 5.5b")
