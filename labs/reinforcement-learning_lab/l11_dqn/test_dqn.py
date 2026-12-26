"""Tests of dqn.py (Lab 11). Run: make test (or python3 test_dqn.py). About half a minute."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import rl  # noqa: E402
import dqn  # noqa: E402

rl.threads()
# 11.1
buf = dqn.ReplayBuffer(5, 2, seed=0)
for i in range(7):
    buf.add([i, -i], i % 2, float(i), [i + 1, -i - 1], i == 6)
check_eq(len(buf), 5, "a full buffer holds its capacity")
check(set(buf.S[:, 0]) == {2.0, 3.0, 4.0, 5.0, 6.0}, "the two oldest entries were overwritten")
s, a, r, s2, d = buf.sample(64)
check(s.shape == (64, 2) and s.dtype == torch.float32 and a.dtype == torch.int64, "tensors of the right kinds")
check(torch.allclose(s2[:, 0], s[:, 0] + 1) and torch.allclose(r, s[:, 0]), "rows stay together")
check(set(d.tolist()) <= {0.0, 1.0} and bool(torch.all(d[s[:, 0] == 6] == 1.0)) and bool(torch.all(d[s[:, 0] < 6] == 0)),
      "terminated as 0 or 1, with its row")

# 11.2, 11.3
rl.seed(1)
net, tgt = dqn.q_network(3, 2), dqn.q_network(3, 2)
s2 = torch.randn(10, 3)
r = torch.ones(10)
done = torch.zeros(10)
done[0] = 1.0
y = dqn.td_target(r, s2, done, tgt, net, 0.9, double=False)
check(torch.allclose(y[1:], 1 + 0.9 * tgt(s2).max(dim=1).values[1:].detach()) and float(y[0]) == 1.0,
      "DQN: r + gamma max of the target network; r alone at the end")
yd = dqn.td_target(r, s2, done, tgt, net, 0.9, double=True)
pick = net(s2).argmax(dim=1)
check(torch.allclose(yd[1:], 1 + 0.9 * tgt(s2)[torch.arange(10), pick][1:].detach()),
      "Double DQN: the online network picks, the target network evaluates")
check(not y.requires_grad and torch.all(yd <= y + 1e-6), "no gradient through the target; double <= max")
batch = (torch.randn(8, 3), torch.randint(0, 2, (8,)), torch.ones(8), torch.randn(8, 3), torch.zeros(8))
loss = dqn.dqn_loss(net, tgt, batch, 0.9, False)
loss.backward()
check(loss.dim() == 0 and net[0].weight.grad is not None and tgt[0].weight.grad is None,
      "a scalar loss; gradients reach the online network only")

# 11.4
a_net, b_net = dqn.q_network(2, 2), dqn.q_network(2, 2)
w0 = b_net[0].weight.detach().clone()
dqn.soft_update(b_net, a_net, 0.25)
check(torch.allclose(b_net[0].weight, 0.75 * w0 + 0.25 * a_net[0].weight), "tau = 0.25 moves a quarter of the way")

# 11.5
with rl.Timer() as t:
    out = dqn.train(seed=0, steps=12_000)
check(len(out["returns"]) == len(out["ends"]) and len(out["max_q"]) == 12, "returns, ends, one max Q per 1,000")
check(np.mean(out["returns"][-5:]) > 3 * np.mean(out["returns"][:5]), "the returns grow in 12,000 steps (%.0f -> %.0f)"
      % (np.mean(out["returns"][:5]), np.mean(out["returns"][-5:])))
out2 = dqn.train(seed=0, steps=1500)
out3 = dqn.train(seed=0, steps=1500)
check(out2["returns"] == out3["returns"] and out2["max_q"] == out3["max_q"], "the same seed, the same run")

# 11.6
rl.seed(3)
zero = dqn.q_network(4, 2)
with torch.no_grad():
    for p in zero.parameters():
        p.zero_()
    zero[4].bias.fill_(100.0)
check(dqn.value_gap(zero, episodes=2) > 80, "a network that says 100 everywhere pushes left and falls at once: "
      "it overestimates by more than 80")
print("  (%.0f s for the 12,000-step run)" % t.seconds)
report("test_dqn")
