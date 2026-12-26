"""Tests of ddpm.py (Lab 4). Run: make test (or python3 test_ddpm.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import gen  # noqa: E402
import ddpm as D  # noqa: E402

gen.seed(4)
gen.threads(1)

# 4.1
b = D.linear_schedule(1000)
check(len(b) == 1000 and abs(b[0].item() - 1e-4) < 1e-12 and abs(b[-1].item() - 0.02) < 1e-12, "1e-4 to 0.02")
s = D.Schedule(b)
check(abs(s.abar[-1].item() - 4.04e-5) < 0.2e-5, "abar_T of the linear schedule is about 4e-5")

# 4.2
c = D.cosine_schedule(1000)
sc = D.Schedule(c)
f = lambda t: math.cos((t / 1000 + 0.008) / 1.008 * math.pi / 2) ** 2  # noqa: E731
check(len(c) == 1000 and abs(sc.abar[499].item() - f(500) / f(0)) < 1e-9, "abar at t = 500 is f(500) / f(0)")
check(c.max().item() <= 0.999 + 1e-12 and sc.abar[-1].item() < 1e-6, "betas clipped; abar_T near 0")

# 4.3
x0 = torch.ones(4, 2)
eps = torch.zeros(4, 2)
t = torch.tensor([0, 10, 500, 999])
xt = D.q_sample(x0, t, eps, s)
check(torch.allclose(xt[:, 0], s.abar[t].sqrt().float()), "with eps = 0, x_t = sqrt(abar_t) x_0")
big = torch.full((200000, 1), 2.0)
xt = D.q_sample(big, torch.full((200000,), 300), torch.randn(200000, 1), s)
ab = s.abar[300].item()
check(abs(xt.mean().item() - 2 * math.sqrt(ab)) < 0.01 and abs(xt.var().item() - (1 - ab)) < 0.01,
      "q(x_t | x_0) has mean sqrt(abar) x_0 and variance 1 - abar")
x1 = torch.full((100000, 1), 2.0)                            # two single steps agree with the closed form
for k in range(2):
    x1 = math.sqrt(s.alphas[k].item()) * x1 + math.sqrt(s.betas[k].item()) * torch.randn(100000, 1)
x2 = D.q_sample(torch.full((100000, 1), 2.0), torch.full((100000,), 1), torch.randn(100000, 1), s)
check(abs(x1.var().item() - x2.var().item()) < 2e-5 and abs(x1.mean().item() - x2.mean().item()) < 2e-3,
      "two steps of q(x_t | x_t-1) give the same distribution as the closed form at t = 2")


class Oracle(torch.nn.Module):                                 # knows the noise: x_0 is always 0
    def __init__(self, sched):
        super().__init__()
        self.s = sched

    def forward(self, x, tt):
        t = (tt * self.s.T).round().long() - 1
        return x / (1 - self.s.abar[t]).sqrt().float().view(-1, *([1] * (x.dim() - 1)))


# 4.4
check(D.ddpm_loss(Oracle(s), torch.zeros(64, 3), s, torch.Generator().manual_seed(0)).item() < 1e-10,
      "a network that predicts the noise exactly has loss 0")
lz = D.ddpm_loss(lambda x, tt: torch.zeros_like(x), torch.randn(4000, 2), s, torch.Generator().manual_seed(0))
check(abs(lz.item() - 1.0) < 0.05, "predicting 0 has loss about 1 (the variance of the noise)")

# 4.5 and 4.6
x = torch.randn(10, 2)
check(torch.allclose(D.p_step(Oracle(s), x, 0, s, None), torch.zeros(10, 2), atol=1e-4),
      "the last step of the oracle returns its x_0 (0)")
fake = lambda xx, tt: 0.3 * xx + 0.1                     # any noise predictor
z = torch.randn(10, 2, generator=torch.Generator().manual_seed(2))
check(torch.allclose(D.p_step(fake, 0.5 * x, 400, s, z), D.p_step(fake, 0.5 * x, 400, s, z, clip=100.0), atol=1e-5),
      "with a clip that never binds, the step through x0_hat equals the step through eps_hat")
check(D.p_step(fake, 3 * x, 0, s, None, clip=1.0).abs().max().item() <= 1.0 + 1e-6,
      "with clip = 1 the last step returns x0_hat clamped to [-1, 1]")
out, kept = D.sample(Oracle(s), 500, (2,), s, torch.Generator().manual_seed(1), keep=(999, 500, 0))
check(out.shape == (500, 2) and out.abs().max().item() < 1e-3, "sampling with the oracle ends at 0")
check(sorted(kept) == [0, 500, 999] and kept[999].std().item() > 0.9, "states kept; x after the first step is noise")

report("test_ddpm")
