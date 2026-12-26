"""Tests of gan.py (Lab 2). Run: make test (or python3 test_gan.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import gen  # noqa: E402
import gan as G  # noqa: E402

gen.seed(2)
gen.threads(1)

# 2.1
r, f = torch.tensor([0.0, 0.0]), torch.tensor([0.0])
check(abs(G.d_loss(r, f).item() - 2 * math.log(2)) < 1e-6, "D undecided (logits 0): loss 2 log 2")
check(G.d_loss(torch.tensor([20.0]), torch.tensor([-20.0])).item() < 1e-6, "a perfect D has loss near 0")

# 2.2 and 2.3
f = torch.tensor([-3.0, 0.0, 3.0])
p = torch.sigmoid(f)
check(torch.allclose(G.g_loss_saturating(f), torch.log(1 - p).mean(), atol=1e-6), "saturating: mean log(1 - D)")
check(torch.allclose(G.g_loss_nonsaturating(f), -torch.log(p).mean(), atol=1e-6), "non-saturating: mean -log D")
x = torch.tensor([-6.0], requires_grad=True)          # D is sure the fake is fake
G.g_loss_saturating(x).backward()
gs = abs(x.grad.item())
x2 = torch.tensor([-6.0], requires_grad=True)
G.g_loss_nonsaturating(x2).backward()
check(gs < 0.01 and abs(x2.grad.item()) > 0.99, "when D rejects the fake, only the non-saturating loss has a gradient")

# 2.4
lin = torch.nn.Linear(2, 1, bias=False)
with torch.no_grad():
    lin.weight.copy_(torch.tensor([[3.0, 4.0]]))       # gradient norm 5 everywhere
pen = G.gradient_penalty(lin, torch.randn(8, 2), torch.randn(8, 2), torch.Generator().manual_seed(0))
check(abs(pen.item() - 16.0) < 1e-4, "a linear critic with |w| = 5 has penalty (5 - 1)^2 = 16")
check(pen.requires_grad, "the penalty can be differentiated with respect to the critic")

# 2.5
g = torch.Generator().manual_seed(0)
real, centres = G.ring(4000, g)
Gn, Dn = G.MLP(2, 2, 64), G.MLP(2, 1, 64)
hist, snaps = G.train_gan(Gn, Dn, real, 2, 200, "nonsat", batch=128, lr=1e-3, gen=g, snap_every=100)
check(len(hist) == 200 and sorted(snaps) == [100, 200] and snaps[200].shape == (2000, 2),
      "200 steps of losses and two snapshots of 2,000 points")
d0 = np.linalg.norm(snaps[100], axis=1).mean()
check(abs(np.linalg.norm(snaps[200], axis=1).mean() - 2.0) < abs(d0 - 2.0) + 0.6, "the samples move to the ring")
hw, _ = G.train_gan(G.MLP(2, 2, 32), G.MLP(2, 1, 32), real, 2, 5, "wgan-gp", batch=64, n_critic=2, gen=g)
check(len(hw) == 5, "the wgan-gp loop runs")

# 2.6
pts = np.concatenate([centres[:3].repeat(50, 0), np.array([[0.0, 0.0]] * 50)])
hit, share = G.mode_coverage(pts, centres, 0.3)
check(hit == 3 and abs(share - 0.75) < 1e-9, "three modes hit, three quarters of the points near a mode")

report("test_gan")
