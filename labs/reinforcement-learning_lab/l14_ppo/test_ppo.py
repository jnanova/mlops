"""Tests of ppo.py (Lab 14). Run: make test (or python3 test_ppo.py). About ten seconds."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import rl  # noqa: E402
import ppo  # noqa: E402

rl.threads()
# 14.1
r = np.array([[1.0], [1.0], [1.0]])
v = np.array([[0.5], [0.5], [0.5]])
nv = np.array([[0.5], [0.5], [0.0]])
e = np.array([[0.0], [0.0], [1.0]])
a0 = ppo.gae(r, v, nv, e, 0.9, 0.0)
check(np.allclose(a0[:, 0], [1 + 0.45 - 0.5, 1 + 0.45 - 0.5, 0.5]), "lambda = 0: the one-step TD errors")
a1 = ppo.gae(r, v, nv, e, 0.9, 1.0)
check(np.allclose(a1[:, 0], [1 + 0.9 + 0.81 - 0.5, 1 + 0.9 - 0.5, 0.5]), "lambda = 1: the return minus the value")
r2 = np.ones((4, 2))
v2 = np.zeros((4, 2))
e2 = np.array([[0, 0], [1, 0], [0, 0], [0, 0]], dtype=float)
a2 = ppo.gae(r2, v2, v2, e2, 1.0, 1.0)
check(np.allclose(a2[:, 0], [2, 1, 2, 1]) and np.allclose(a2[:, 1], [4, 3, 2, 1]), "the sum stops at an end")

# 14.2
torch.manual_seed(0)
logits = torch.randn(5, 2, requires_grad=True)
dist = torch.distributions.Categorical(logits=logits)
acts = torch.tensor([0, 1, 1, 0, 1])
old = dist.log_prob(acts).detach()
adv = torch.tensor([1.0, -1.0, 2.0, 0.5, -0.5])
ret = torch.zeros(5)
vals = torch.zeros(5)
loss, dg = ppo.ppo_loss(dist, acts, old, adv, ret, vals, 0.2, 0.5, 0.0, False)
check(np.isclose(float(loss.detach()), -float(adv.mean())) and dg["clipped"] == 0.0 and abs(dg["kl"]) < 1e-7,
      "at the old policy: the ratio is 1, the loss is -mean(A), nothing is clipped")
new = torch.distributions.Categorical(logits=logits.detach() + torch.tensor([[3.0, 0.0]]))
loss2, dg2 = ppo.ppo_loss(new, acts, old, adv, ret, vals, 0.2, 0.5, 0.0, False)
ratio = (new.log_prob(acts) - old).exp()
expect = -torch.min(ratio * adv, ratio.clamp(0.8, 1.2) * adv).mean()
check(torch.isclose(loss2, expect) and dg2["clipped"] > 0 and dg2["kl"] > 0, "far from the old policy: clipped")
g = torch.distributions.Normal(torch.zeros(3, 2), torch.ones(3, 2))
acts_c = torch.zeros(3, 2)
loss3, _ = ppo.ppo_loss(g, acts_c, g.log_prob(acts_c).sum(-1), torch.ones(3), torch.ones(3), torch.zeros(3), 0.2,
                        0.5, 0.0, True)
check(np.isclose(float(loss3.detach()), -1.0 + 0.5 * 0.5), "a Gaussian policy: log-probabilities summed over the dimensions")

# 14.3, 14.4
with rl.Timer() as t:
    out = ppo.train("CartPole-v1", 30_000, seed=0, **ppo.CONFIGS["CartPole-v1"])
check(np.mean(out["returns"][-10:]) > 3 * np.mean(out["returns"][:10]), "PPO learns in 30,000 steps (%.0f -> %.0f)"
      % (np.mean(out["returns"][:10]), np.mean(out["returns"][-10:])))
check(len(out["diag"]) == 30_000 // 512 and all(0 <= d["clipped"] <= 1 for d in out["diag"]), "one record an update")
check(all(e <= 30_000 for e in out["ends"]) and out["ends"] == sorted(out["ends"]), "episode ends in order")
o1 = ppo.train("CartPole-v1", 1024, seed=4, **ppo.CONFIGS["CartPole-v1"])
o2 = ppo.train("CartPole-v1", 1024, seed=4, **ppo.CONFIGS["CartPole-v1"])
check(o1["returns"] == o2["returns"] and o1["diag"] == o2["diag"], "repeatable")
print("  (%.0f s for the 30,000-step run)" % t.seconds)
report("test_ppo")
