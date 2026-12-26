"""pg.py (Lab 13): policy-gradient methods on CartPole-v1: the score of a softmax policy by hand and by autograd,
returns-to-go, REINFORCE, REINFORCE with a learnt baseline, the variance of the gradient with and without it, and
one-step actor-critic.

    linear_policy_probs(W, b, s)       pi(. | s) = softmax(W s + b) for a linear softmax policy             (given)
    score_by_hand(W, b, s, a)          the gradient of log pi(a | s) with respect to W and b, by the formula
                                       (one-hot(a) - pi(. | s)) s^T and (one-hot(a) - pi(. | s))
    returns_to_go(rewards, gamma)      G_t = r_t + gamma r_t+1 + ... for every t
    policy_net(), value_net()          small MLPs: 4 -> 64 -> 64 -> 2 logits, and 4 -> 64 -> 64 -> 1      (given)
    run_episode(env, pnet, seed=None)  one episode with actions sampled from the policy; returns (states, actions,
                                       rewards, terminated)                                                   (given)
    reinforce(episodes, baseline=False, seed=0, lr=1e-3)   REINFORCE, one update per episode; with baseline, a
                                       value network learnt alongside and G_t - V(s_t) in place of G_t; returns
                                       (the returns of the episodes, the policy network, the value network)
    gradient_samples(pnet, vnet, episodes, seed)   the policy gradient estimated from each of `episodes`
                                       episodes, without and with the baseline vnet: two arrays (episodes, params)
    actor_critic(episodes, seed=0, lr_pi=1e-3, lr_v=3e-3)   one-step actor-critic: after every step, the TD error
                                       delta = r + gamma V(s') - V(s) moves the critic and is the actor's advantage
"""
import os
import sys

import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402

GAMMA = 0.99


def linear_policy_probs(W, b, s):
    z = W @ s + b
    z = z - z.max()
    p = np.exp(z)
    return p / p.sum()


def score_by_hand(W, b, s, a):
    # TODO 13.1: The score of a softmax policy
    raise NotImplementedError("TODO 13.1")


def returns_to_go(rewards, gamma):
    # TODO 13.2: Returns-to-go
    raise NotImplementedError("TODO 13.2")


def policy_net():
    return nn.Sequential(nn.Linear(4, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 2))


def value_net():
    return nn.Sequential(nn.Linear(4, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 1))


def run_episode(env, pnet, seed=None):
    s, _ = env.reset(seed=seed)
    S, A, R = [], [], []
    while True:
        with torch.no_grad():
            a = int(torch.distributions.Categorical(logits=pnet(torch.as_tensor(s, dtype=torch.float32))).sample())
        s2, r, terminated, truncated, _ = env.step(a)
        S.append(s)
        A.append(a)
        R.append(r)
        s = s2
        if terminated or truncated:
            return np.array(S, dtype=np.float32), np.array(A), np.array(R), terminated


def reinforce(episodes, baseline=False, seed=0, lr=1e-3):
    rl.seed(seed)                                    # before the networks: the same run every time
    pnet, vnet = policy_net(), value_net()
    popt = torch.optim.Adam(pnet.parameters(), lr=lr)
    vopt = torch.optim.Adam(vnet.parameters(), lr=3 * lr)
    env = gym.make("CartPole-v1")
    rets = []
    for i in range(episodes):
        S, A, R, _ = run_episode(env, pnet, seed=seed * 100_000 + i)
        rets.append(R.sum())
        # TODO 13.3: REINFORCE, with and without a baseline
        raise NotImplementedError("TODO 13.3")
    return np.array(rets), pnet, vnet


def gradient_samples(pnet, vnet, episodes, seed):
    env = gym.make("CartPole-v1")
    torch.manual_seed(seed)
    plain, based = [], []
    for i in range(episodes):
        S, A, R, _ = run_episode(env, pnet, seed=seed + i)
        S, A = torch.as_tensor(S), torch.as_tensor(A)
        G = torch.as_tensor(returns_to_go(R, GAMMA), dtype=torch.float32)
        # TODO 13.4: The variance of the gradient estimate
        raise NotImplementedError("TODO 13.4")
    return np.array(plain), np.array(based)


def actor_critic(episodes, seed=0, lr_pi=1e-3, lr_v=3e-3):
    rl.seed(seed)
    pnet, vnet = policy_net(), value_net()
    popt = torch.optim.Adam(pnet.parameters(), lr=lr_pi)
    vopt = torch.optim.Adam(vnet.parameters(), lr=lr_v)
    env = gym.make("CartPole-v1")
    rets = []
    for i in range(episodes):
        s, _ = env.reset(seed=seed * 100_000 + i)
        ret, discount = 0.0, 1.0
        while True:
            # TODO 13.5: One-step actor-critic
            raise NotImplementedError("TODO 13.5")
            s = s2
            if terminated or truncated:
                break
        rets.append(ret)
    return np.array(rets), pnet
