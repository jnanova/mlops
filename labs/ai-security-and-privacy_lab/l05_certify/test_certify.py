"""Tests of certify.py (Lab 5). Run: make test (or python3 test_certify.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from scipy.stats import norm  # noqa: E402

from labtest import check, report  # noqa: E402
import sec  # noqa: E402
import certify as C  # noqa: E402

sec.seed(5)
sec.threads(1)
g = torch.Generator().manual_seed(5)
mlp = C.MLP((784, 32, 32, 10))
x = torch.rand(8, 1, 28, 28, generator=g)
y = mlp(x).argmax(1)

# 5.1
layer = mlp.layers[0]
lo_in, hi_in = torch.zeros(1, 784), torch.ones(1, 784) * 0.1
lo, hi = C.interval_linear(layer, lo_in, hi_in)
pts = torch.rand(500, 784, generator=g) * 0.1
out = layer(pts)
check(((out >= lo - 1e-5) & (out <= hi + 1e-5)).all(), "every point of the box lands within the bounds")
corner = torch.where(layer.weight[0] > 0, hi_in[0], lo_in[0])
check(abs(layer(corner.unsqueeze(0))[0, 0].item() - hi[0, 0].item()) < 1e-5,
      "the bound of one layer is reached (tight)")
# 5.2
lo, hi = C.ibp_bounds(mlp, x, 0.0)
check(torch.allclose(lo, mlp(x), atol=1e-5) and torch.allclose(hi, mlp(x), atol=1e-5),
      "eps 0: the bounds are the logits")
lo, hi = C.ibp_bounds(mlp, x[:1], 0.05)
samp = (x[:1] + (torch.rand(300, 1, 28, 28, generator=g) * 2 - 1) * 0.05).clamp(0, 1)
z = mlp(samp)
check(((z >= lo - 1e-5) & (z <= hi + 1e-5)).all(), "the logits of points of the box lie within the bounds")
# 5.3
check(C.ibp_certified(mlp, x, y, 0.0).all(), "at eps 0 every correctly classified image is certified")
check(not C.ibp_certified(mlp, x, (y + 1) % 10, 0.0).any(), "a wrong label is never certified")
check(C.ibp_certified(mlp, x, y, 0.5).sum() <= C.ibp_certified(mlp, x, y, 0.001).sum(),
      "fewer certified at larger eps")
# 5.4
check(abs(C.ibp_loss(mlp, x, y, 0.01, kappa=1.0).item() - F.cross_entropy(mlp(x), y).item()) < 1e-5,
      "kappa 1: plain CE")
check(C.ibp_loss(mlp, x, y, 0.05, kappa=0.0).item() >= F.cross_entropy(mlp(x), y).item(),
      "the worst logits cost more")
# 5.5
check(abs(C.cp_lower(1000, 1000, 0.001) - 0.001 ** (1 / 1000)) < 1e-9, "all successes: alpha^(1/n)")
check(C.cp_lower(0, 100, 0.05) == 0.0, "no successes: 0")
check(C.cp_lower(60, 100, 0.05) < 0.6 < C.cp_lower(80, 100, 0.05) + 0.2, "below the observed share")


class Const(torch.nn.Module):
    def __init__(self, c):
        super().__init__()
        self.c = c

    def forward(self, x):
        return F.one_hot(torch.full((x.shape[0],), self.c), 10).float()


class Coin(torch.nn.Module):
    def forward(self, x):                                   # class 0 or 1 by the sign of the first noisy pixel
        return F.one_hot((x.flatten(1)[:, 0] > x.flatten(1)[:, 0].median()).long(), 10).float()


# 5.6 to 5.8
cnt = C.smooth_counts(Const(3), x[0], 0.25, 2500, g, batch=1000)
check(cnt.sum().item() == 2500 and cnt[3].item() == 2500, "counts sum to n, in batches")
check(C.smooth_predict(Const(3), x[0], 0.25, 100, 0.001, g) == 3, "a constant model's class is predicted")
check(C.smooth_predict(Coin(), x[0], 0.25, 100, 0.001, g) == -1, "a coin toss makes the smoothed classifier abstain")
c, r = C.smooth_certify(Const(7), x[0], 0.5, 100, 1000, 0.001, g)
check(c == 7 and abs(r - 0.5 * norm.ppf(0.001 ** (1 / 1000))) < 1e-6,
      "radius sigma * Phi^-1(p_A) for all-correct counts")
check(C.smooth_certify(Coin(), x[0], 0.5, 100, 1000, 0.001, g) == (-1, 0.0), "abstains when p_A < 0.5")
report("test_certify")
