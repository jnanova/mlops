"""offline.py (Lab 12): learning from logged data on CartPole-v1: data sets logged by an expert and by a noisy
behaviour policy, behaviour cloning, Q-learning on a fixed data set (offline DQN) against conservative Q-learning
(CQL), and DAgger.

    load_expert()                      the expert Q-network of the course (models/cartpole_expert.pt, made by Lab 11's
                                       DQN); expert_act(s) is its greedy action                               (given)
    mlp(n_in, n_out, hidden=64)        an MLP with two hidden layers of ReLUs                                 (given)
    collect(act, episodes, eps, seed)  episodes of CartPole-v1 in which act(s) is taken, or with probability eps a
                                       random action; returns a dict of arrays s, a, r, s2, term and the returns
    train_bc(S, A, steps=2000, seed=0) behaviour cloning: a policy network trained by cross-entropy on (S, A)
    cql_loss(q, q_target, batch, gamma, alpha)   the TD (Huber) loss, plus alpha times the mean over the batch of
                                       logsumexp_a Q(s, a) - Q(s, a_logged); alpha = 0 gives plain offline DQN
    train_offline(data, alpha, steps=10_000, seed=0)   Q-learning on the fixed data set; returns (the network, the
                                       mean over the data's states of max_a Q, after every 500 steps)
    dagger(rounds, per_round, seed=0)  DAgger: start from per_round states drawn at random from one expert episode
                                       (the first per_round of expert_order(seed)); each round, run the learner for
                                       one episode, draw per_round of the states it reached, ask the expert what it
                                       would have done there, add them, retrain; returns the greedy returns after
                                       each round
    expert_order(seed)                 one expert episode (seed) and a random order of its states       (given)
    greedy_returns(net, episodes=20, seed=10_000)   the returns of argmax net(s)                              (given)
"""
import os
import sys

import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402


def mlp(n_in, n_out, hidden=64):
    return nn.Sequential(nn.Linear(n_in, hidden), nn.ReLU(), nn.Linear(hidden, hidden), nn.ReLU(),
                         nn.Linear(hidden, n_out))


_EXPERT = None


def load_expert():
    global _EXPERT
    if _EXPERT is None:
        net = mlp(4, 2, hidden=128)
        net.load_state_dict(torch.load(rl.model_path("cartpole_expert.pt"), weights_only=True))
        net.eval()
        _EXPERT = net
    return _EXPERT


def expert_act(s):
    with torch.no_grad():
        return int(load_expert()(torch.as_tensor(s, dtype=torch.float32)).argmax())


def greedy_returns(net, episodes=20, seed=10_000):
    with torch.no_grad():
        return rl.evaluate("CartPole-v1", lambda s: int(net(torch.as_tensor(s, dtype=torch.float32)).argmax()),
                           episodes=episodes, seed=seed)


def collect(act, episodes, eps, seed):
    env = gym.make("CartPole-v1")
    rng = rl.rng(seed)
    S, A, R, S2, D, rets = [], [], [], [], [], []
    for i in range(episodes):
        s, _ = env.reset(seed=seed + i)
        ret = 0.0
        # TODO 12.1: Logging data
        raise NotImplementedError("TODO 12.1")
        rets.append(ret)
    f = lambda x, t: np.array(x, dtype=t)            # noqa: E731
    return {"s": f(S, np.float32), "a": f(A, np.int64), "r": f(R, np.float32), "s2": f(S2, np.float32),
            "term": f(D, np.float32), "returns": f(rets, np.float64)}


def train_bc(S, A, steps=2000, seed=0, batch=256):
    rl.seed(seed)
    net = mlp(S.shape[1], 2)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    S, A = torch.as_tensor(S), torch.as_tensor(A)
    g = torch.Generator().manual_seed(seed)
    # TODO 12.2: Behaviour cloning
    raise NotImplementedError("TODO 12.2")
    return net


def cql_loss(q, q_target, batch, gamma, alpha):
    s, a, r, s2, term = batch
    # TODO 12.3: The conservative Q-learning loss
    raise NotImplementedError("TODO 12.3")


def train_offline(data, alpha, steps=10_000, seed=0, batch=256, gamma=0.99, tau=0.005, lr=3e-4):
    rl.seed(seed)
    q, q_target = mlp(4, 2, 128), mlp(4, 2, 128)
    q_target.load_state_dict(q.state_dict())
    opt = torch.optim.Adam(q.parameters(), lr=lr)
    T = {k: torch.as_tensor(v) for k, v in data.items() if k != "returns"}
    n = len(T["s"])
    g = torch.Generator().manual_seed(seed)
    qmax = []
    # TODO 12.4: Q-learning on a fixed data set
    raise NotImplementedError("TODO 12.4")
    return q, qmax


def expert_order(seed):
    """one expert episode and a random order of its states: behaviour cloning on n states takes the first n"""
    ep = collect(expert_act, 1, 0.0, seed)
    return ep, rl.rng(seed).permutation(len(ep["s"]))


def dagger(rounds, per_round, seed=0, steps=2000):
    env = gym.make("CartPole-v1")
    rng = rl.rng(seed + 1)
    first, order = expert_order(seed)
    S, A = list(first["s"][order[:per_round]]), list(first["a"][order[:per_round]])
    scores = []
    net = train_bc(np.array(S), np.array(A), steps, seed)
    scores.append(float(np.mean(greedy_returns(net))))
    for k in range(1, rounds + 1):
        # TODO 12.5: DAgger
        raise NotImplementedError("TODO 12.5")
        scores.append(float(np.mean(greedy_returns(net))))
    return scores
