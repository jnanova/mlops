"""rlvr.py (Lab 15): reinforcement learning with verifiable rewards on the course's small language model (adder.py).

The model is a policy: the state is the text so far, an action is the next token, and an episode is one answer.
The reward comes at the end, from a program that checks the answer (a verifier). The update is REINFORCE with the
group baseline of GRPO and a KL penalty that keeps the policy near the pretrained model (the reference).

    answer_logp(model, seqs)          log pi(token) of every answer token of each row, and the mask of those tokens
                                      (tensors (n, 9): position t holds the token at t + 1)
    exact_reward(ans, pairs)          1 if the answer is the sum, else 0                        (a correct verifier)
    last_digit_reward(ans, pairs)     1 if the answer's last digit is the sum's last digit       (a verifier that
                                      checks too little; given)
    group_advantages(r, group, scale=True)   for each group of answers to one prompt: the reward minus the group's
                                      mean, divided by the group's standard deviation if scale (all-equal group: 0)
    kl_k3(logp, ref_logp)             exp(d) - d - 1 with d = ref_logp - logp: an estimate of the KL divergence
                                      KL(pi || ref) from tokens sampled by pi, never negative
    pass_at_k(n, c, k)                the unbiased estimate of pass@k from n samples of which c are right
    evaluate(model, pairs, n=16, temp=1.0, seed=0)   the number right of n sampled answers to each problem (given)
    greedy_accuracy(model, pairs), report(model, pairs, label)   greedy answers right or not; a printed summary
                                      (given)
    grpo(model, steps=150, ...)       the training loop (one step of it is yours); returns the policy and its history
"""
import copy
import os
import sys

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402
import adder as A  # noqa: E402


def answer_logp(model, seqs):
    # TODO 15.1: The log-probability of each answer token
    raise NotImplementedError("TODO 15.1")


def exact_reward(ans, pairs):
    # TODO 15.2: A verifier
    raise NotImplementedError("TODO 15.2")


def last_digit_reward(ans, pairs):
    return np.array([1.0 if s and s.isdigit() and s[-1] == str((a + b) % 10) else 0.0
                     for s, (a, b) in zip(ans, pairs)])


REWARDS = {"exact": exact_reward, "last digit": last_digit_reward}


def group_advantages(r, group, scale=True):
    # TODO 15.3: The group baseline
    raise NotImplementedError("TODO 15.3")


def kl_k3(logp, ref_logp):
    # TODO 15.4: The KL penalty, token by token
    raise NotImplementedError("TODO 15.4")


def pass_at_k(n, c, k):
    # TODO 15.5: pass@k without bias
    raise NotImplementedError("TODO 15.5")


@torch.no_grad()
def evaluate(model, pairs, n=16, temp=1.0, seed=0):
    gen = torch.Generator().manual_seed(seed)
    x = A.prompts(pairs).repeat_interleave(n, dim=0)
    right = exact_reward(A.answers(A.sample(model, x, temp, gen)), [p for p in pairs for _ in range(n)])
    return right.reshape(len(pairs), n).sum(axis=1).astype(int)


def greedy_accuracy(model, pairs):
    return exact_reward(A.answers(A.sample(model, A.prompts(pairs), 0)), pairs)


def report(model, pairs, label, ks=(1, 4, 16), n=16):
    c = evaluate(model, pairs, n)
    carry = A.is_carry(pairs)
    g = greedy_accuracy(model, pairs)
    line = "  %-34s greedy %.3f (carry %.3f); sampled at temperature 1: " % (label, g.mean(), g[carry].mean())
    line += ", ".join("pass@%d %.3f" % (k, pass_at_k(n, c, k).mean()) for k in ks)
    print(line, flush=True)
    return c, g


def grpo(model, steps=150, prompts=64, group=8, beta=0.02, lr=1e-4, reward="exact", scale=True, seed=0,
         train=None):
    """GRPO with one gradient step per batch (so PPO's ratio is 1 and its clip never acts). The history holds,
    for each step: the mean reward, the share of sampled answers that are exactly right, and the mean KL to the
    reference per answer."""
    train = train if train is not None else A.split()[0]
    rl.seed(seed)
    ref = copy.deepcopy(model).eval().requires_grad_(False)
    pol = copy.deepcopy(model).train()
    opt = torch.optim.Adam(pol.parameters(), lr=lr)
    gen = torch.Generator().manual_seed(seed)
    pick = rl.rng(seed)
    hist = {"reward": [], "exact": [], "kl": []}
    for it in range(steps):
        # TODO 15.6: One step of GRPO
        raise NotImplementedError("TODO 15.6")
        hist["reward"].append(float(r.mean()))
        hist["exact"].append(float(exact_reward(ans, pairs).mean()))
        hist["kl"].append(float(kl.detach().sum(dim=1).mean()))
    return pol.eval(), hist
