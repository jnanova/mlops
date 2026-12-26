"""dqn.py (Lab 11): deep Q-networks on CartPole-v1 (PyTorch, on the CPU): a replay buffer, a Q-network, the TD target
of DQN and of Double DQN with the Huber loss, a slowly moving target network, epsilon-greedy exploration with a
decaying epsilon, and a check of how far the learnt values overestimate the returns.

    ReplayBuffer(capacity, obs_dim, seed)   .add(s, a, r, s2, terminated); .sample(n) -> five tensors; len()
    q_network(obs_dim, n_actions, hidden=128)   an MLP: obs_dim -> hidden -> hidden -> n_actions (ReLU)    (given)
    epsilon(t, start=0.9, end=0.01, decay=2500)   end + (start - end) exp(-t / decay)                         (given)
    td_target(r, s2, done, target_net, online_net, gamma, double)   r + gamma (1 - done) Q_target(s2, a*), with
                                       a* = argmax Q_target(s2, .) (DQN) or argmax Q_online(s2, .) (Double DQN)
    dqn_loss(net, target_net, batch, gamma, double)   the Huber loss between Q(s, a) and the TD target
    soft_update(target_net, net, tau)  target <- (1 - tau) target + tau net, parameter by parameter
    train(seed, steps=40_000, double=False, ..., reward_noise=0.0)   one run; returns a dict: the returns of the
                                       episodes, the step at which each ended, the largest Q of each 1,000 steps'
                                       batches, the network; with reward_noise, the learner sees noisy rewards
    greedy_returns(net, episodes=20, seed=10_000)   the returns of the greedy policy                          (given)
    value_gap(net, episodes=5, seed=20_000, gamma=0.99)   along greedy episodes: the mean of Q(s_t, a_t) minus
                                       the discounted return that actually followed (counting a cut-off episode
                                       as going on for ever with reward 1 a step: CartPole's returns cannot exceed
                                       1 / (1 - gamma) = 100)
"""
import os
import sys

import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402


class ReplayBuffer:
    def __init__(self, capacity, obs_dim, seed=0):
        self.S = np.zeros((capacity, obs_dim), np.float32)
        self.A = np.zeros(capacity, np.int64)
        self.R = np.zeros(capacity, np.float32)
        self.S2 = np.zeros((capacity, obs_dim), np.float32)
        self.D = np.zeros(capacity, np.float32)
        self.capacity, self.n = capacity, 0
        self.rng = rl.rng(seed)

    def __len__(self):
        return min(self.n, self.capacity)

    def add(self, s, a, r, s2, terminated):
        # TODO 11.1a: The replay buffer: storing
        raise NotImplementedError("TODO 11.1a")

    def sample(self, n):
        # TODO 11.1b: The replay buffer: sampling
        raise NotImplementedError("TODO 11.1b")


def q_network(obs_dim, n_actions, hidden=128):
    return nn.Sequential(nn.Linear(obs_dim, hidden), nn.ReLU(), nn.Linear(hidden, hidden), nn.ReLU(),
                         nn.Linear(hidden, n_actions))


def epsilon(t, start=0.9, end=0.01, decay=2500):
    return end + (start - end) * np.exp(-t / decay)


def td_target(r, s2, done, target_net, online_net, gamma, double):
    # TODO 11.2: The TD target of DQN and of Double DQN
    raise NotImplementedError("TODO 11.2")


def dqn_loss(net, target_net, batch, gamma, double):
    s, a, r, s2, done = batch
    # TODO 11.3: The loss
    raise NotImplementedError("TODO 11.3")


def soft_update(target_net, net, tau):
    # TODO 11.4: The target network
    raise NotImplementedError("TODO 11.4")


def train(seed, steps=40_000, double=False, lr=3e-4, batch=128, gamma=0.99, tau=0.005, start=1000,
          capacity=100_000, env_id="CartPole-v1", reward_noise=0.0):
    """reward_noise > 0: the learner is told r + reward_noise * N(0, 1) instead of r (the mean is unchanged)"""
    rl.seed(seed)                                    # before the networks are made: the same run every time
    env = gym.make(env_id)
    obs_dim, n_act = env.observation_space.shape[0], env.action_space.n
    net, target_net = q_network(obs_dim, n_act), q_network(obs_dim, n_act)
    target_net.load_state_dict(net.state_dict())
    opt = torch.optim.AdamW(net.parameters(), lr=lr, amsgrad=True)
    buf = ReplayBuffer(capacity, obs_dim, seed)
    rng = rl.rng(seed)
    noise = rl.rng(seed + 1_000_000)
    out = {"returns": [], "ends": [], "max_q": [], "net": net}
    s, _ = env.reset(seed=seed)
    ret, max_q = 0.0, -np.inf
    for t in range(steps):
        # TODO 11.5: The training loop
        raise NotImplementedError("TODO 11.5")
        if (t + 1) % 1000 == 0:
            out["max_q"].append(max_q)
            max_q = -np.inf
    return out


def greedy_returns(net, episodes=20, seed=10_000, env_id="CartPole-v1"):
    pol = lambda s: int(net(torch.as_tensor(s, dtype=torch.float32)).argmax())   # noqa: E731
    with torch.no_grad():
        return rl.evaluate(env_id, pol, episodes=episodes, seed=seed)


def value_gap(net, episodes=5, seed=20_000, gamma=0.99, env_id="CartPole-v1"):
    env = gym.make(env_id)
    gaps = []
    for i in range(episodes):
        s, _ = env.reset(seed=seed + i)
        qs, rs = [], []
        while True:
            with torch.no_grad():
                q = net(torch.as_tensor(s, dtype=torch.float32))
            a = int(q.argmax())
            qs.append(float(q[a]))
            s, r, terminated, truncated, _ = env.step(a)
            rs.append(r)
            if terminated or truncated:
                break
        # TODO 11.6: How far do the values overestimate?
        raise NotImplementedError("TODO 11.6")
    return float(np.mean(gaps))
