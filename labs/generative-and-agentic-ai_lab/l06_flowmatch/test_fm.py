"""Tests of fm.py (Lab 6). Run: make test (or python3 test_fm.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import gen  # noqa: E402
import fm as F  # noqa: E402

gen.seed(6)
gen.threads(1)

# 6.1
x0, x1 = torch.tensor([[0.0, 0.0], [2.0, 2.0]]), torch.tensor([[1.0, 0.0], [0.0, 0.0]])
xt, v = F.cfm_target(x0, x1, torch.tensor([0.25, 0.5]))
check(torch.allclose(xt, torch.tensor([[0.25, 0.0], [1.0, 1.0]])) and torch.allclose(v, x1 - x0),
      "x_t on the segment, velocity x1 - x0")

# 6.2
class Const(torch.nn.Module):
    def forward(self, x, t):
        return torch.ones_like(x)
check(abs(F.cfm_loss(Const(), torch.zeros(8, 2), torch.ones(8, 2)).item()) < 1e-9, "a perfect constant field: 0")
check(abs(F.cfm_loss(Const(), torch.zeros(8, 2), torch.zeros(8, 2)).item() - 1) < 1e-9, "error 1 everywhere: 1")

# 6.3
a = torch.tensor([[0.0, 0.0], [10.0, 0.0], [20.0, 0.0]])
b = torch.tensor([[20.5, 0.0], [0.5, 0.0], [10.5, 0.0]])
check(torch.allclose(F.ot_pairs(a, b), torch.tensor([[0.5, 0.0], [10.5, 0.0], [20.5, 0.0]])), "nearest pairing")
g = torch.Generator().manual_seed(0)
p, q = torch.randn(64, 2, generator=g), torch.randn(64, 2, generator=g)
check(((p - F.ot_pairs(p, q)) ** 2).sum() < ((p - q) ** 2).sum(), "OT pairs are closer than random pairs")

# 6.4 and 6.5
class Toward(torch.nn.Module):                     # the field of the pairs (x0 = 0, x1): v = x / t
    def forward(self, x, t):
        return x / t[:, None].clamp(min=1e-6)
start = torch.randn(100, 2, generator=g)
end = F.integrate(Toward(), start, 10)
check(end.abs().max().item() < 1e-5, "the field x / t carries every point to 0 in a straight line")
path = F.integrate(Toward(), start, 10, keep=True)
check(path.shape == (11, 100, 2) and torch.allclose(path[0], start), "the path has steps + 1 states")
check(abs(F.straightness(path)) < 1e-5, "straight paths have straightness 0")
ang = torch.linspace(0, 3.14159, 51)
arc = torch.stack([torch.cos(ang), torch.sin(ang)], 1)[:, None, :]
check(abs(F.straightness(arc) - (1 - 2 / 3.14159)) < 1e-3, "a half circle: 1 - 2 / pi")

# 6.6
net = F.FieldMLP(2, hidden=16)
x0r, x1r = F.reflow_pairs(net, 50, steps=5, gen=torch.Generator().manual_seed(1))
check(x0r.shape == (50, 2) and torch.allclose(x0r, F.integrate(net, x1r, 5)), "x0 is where the model takes x1")

report("test_fm")
