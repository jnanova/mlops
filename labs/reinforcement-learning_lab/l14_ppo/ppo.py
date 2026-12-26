"""ppo.py (Lab 14): proximal policy optimisation, written out: several environments stepped together, generalised
advantage estimation by hand, the clipped objective, a categorical policy for CartPole-v1 and Acrobot-v1 and a
Gaussian one for Pendulum-v1, and the switches for the ablations.

    make_envs(env_id, n, seed)         n copies stepped together (Gymnasium's SyncVectorEnv, autoreset in the same
                                       step: an ended episode's last observation is in info["final_obs"])   (given)
    ActorCritic(obs_dim, act_dim, continuous)   two MLPs (64-64, tanh): the policy and the value; .dist(obs) is a
                                       Categorical (logits) or a Normal (mean, a learnt log standard deviation) (given)
    gae(rewards, values, next_values, ends, gamma, lam)   advantages A_t = delta_t + gamma lam A_t+1, with
                                       delta_t = r_t + gamma next_values_t - values_t; the sum stops where ends_t is 1
                                       (arrays (T, n))
    ppo_loss(dist, actions, old_logp, adv, ret, values, clip, vf_coef, ent_coef, continuous)   the clipped
                                       surrogate, the value loss and the entropy bonus; returns (loss, a dict of
                                       diagnostics: the share of clipped ratios and the approximate KL)
    train(env_id, total_steps, seed=0, **config)   one run; returns a dict: the returns and the step at which each
                                       episode ended, the diagnostics of each update, the network
    CONFIGS                            the settings used for each environment                                (given)
"""
import os
import sys

import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402

CONFIGS = {
    "CartPole-v1": dict(n_envs=4, n_steps=128, lr=1e-3, epochs=4, minibatches=4, gamma=0.99, lam=0.95, clip=0.2,
                        ent_coef=0.01),
    "Acrobot-v1": dict(n_envs=4, n_steps=128, lr=1e-3, epochs=4, minibatches=4, gamma=0.99, lam=0.95, clip=0.2,
                       ent_coef=0.01),
    "Pendulum-v1": dict(n_envs=4, n_steps=512, lr=1e-3, epochs=10, minibatches=32, gamma=0.9, lam=0.95, clip=0.2,
                        ent_coef=0.0),
}


def make_envs(env_id, n, seed):
    envs = gym.make_vec(env_id, num_envs=n, vectorization_mode="sync",
                        vector_kwargs={"autoreset_mode": gym.vector.AutoresetMode.SAME_STEP})
    envs.action_space.seed(seed)
    return envs


def _layer(i, o, std=np.sqrt(2)):
    lay = nn.Linear(i, o)
    nn.init.orthogonal_(lay.weight, std)
    nn.init.zeros_(lay.bias)
    return lay


class ActorCritic(nn.Module):
    def __init__(self, obs_dim, act_dim, continuous):
        super().__init__()
        self.continuous = continuous
        self.v = nn.Sequential(_layer(obs_dim, 64), nn.Tanh(), _layer(64, 64), nn.Tanh(), _layer(64, 1, 1.0))
        self.pi = nn.Sequential(_layer(obs_dim, 64), nn.Tanh(), _layer(64, 64), nn.Tanh(), _layer(64, act_dim, 0.01))
        if continuous:
            self.log_std = nn.Parameter(torch.zeros(act_dim))

    def dist(self, obs):
        if self.continuous:
            return torch.distributions.Normal(self.pi(obs), self.log_std.exp())
        return torch.distributions.Categorical(logits=self.pi(obs))

    def log_prob(self, dist, actions):
        lp = dist.log_prob(actions)
        return lp.sum(-1) if self.continuous else lp


def gae(rewards, values, next_values, ends, gamma, lam):
    # TODO 14.1: Generalised advantage estimation
    raise NotImplementedError("TODO 14.1")


def ppo_loss(dist, actions, old_logp, adv, ret, values, clip, vf_coef, ent_coef, continuous):
    # TODO 14.2: The clipped objective
    raise NotImplementedError("TODO 14.2")


def train(env_id, total_steps, seed=0, n_envs=4, n_steps=128, lr=1e-3, epochs=4, minibatches=4, gamma=0.99,
          lam=0.95, clip=0.2, ent_coef=0.01, vf_coef=0.5, norm_adv=True, anneal=True, max_grad=0.5):
    rl.seed(seed)
    envs = make_envs(env_id, n_envs, seed)
    continuous = isinstance(envs.single_action_space, gym.spaces.Box)
    obs_dim = envs.single_observation_space.shape[0]
    act_dim = envs.single_action_space.shape[0] if continuous else envs.single_action_space.n
    net = ActorCritic(obs_dim, act_dim, continuous)
    opt = torch.optim.Adam(net.parameters(), lr=lr, eps=1e-5)
    obs, _ = envs.reset(seed=seed)
    obs = torch.as_tensor(obs, dtype=torch.float32)
    updates = total_steps // (n_envs * n_steps)
    out = {"returns": [], "ends": [], "diag": [], "net": net}
    running = np.zeros(n_envs)
    step = 0
    for u in range(updates):
        if anneal:
            opt.param_groups[0]["lr"] = lr * (1 - u / updates)
        O, A, LP, R, V, NV, E = [], [], [], [], [], [], []
        # TODO 14.3: Collecting a batch, with time limits handled properly
        raise NotImplementedError("TODO 14.3")
        bO = torch.stack(O).reshape(-1, obs_dim)
        bA = torch.stack(A).reshape((-1, act_dim) if continuous else (-1,))
        bLP = torch.stack(LP).reshape(-1)
        bAdv = torch.as_tensor(adv, dtype=torch.float32).reshape(-1)
        bR = torch.as_tensor(ret, dtype=torch.float32).reshape(-1)
        n = len(bO)
        size = n // minibatches
        diag = []
        # TODO 14.4: The update: epochs of minibatches
        raise NotImplementedError("TODO 14.4")
        out["diag"].append({k: float(np.mean([d[k] for d in diag])) for k in diag[0]})
    envs.close()
    return out


def evaluate(net, env_id, episodes=10, seed=10_000):
    """the returns of the deterministic policy: the most likely action, or the Gaussian's mean"""
    def act(s):
        with torch.no_grad():
            x = torch.as_tensor(s, dtype=torch.float32)
            if net.continuous:
                return np.clip(net.pi(x).numpy(), -2.0, 2.0)
            return int(net.pi(x).argmax())
    return rl.evaluate(env_id, act, episodes=episodes, seed=seed)
