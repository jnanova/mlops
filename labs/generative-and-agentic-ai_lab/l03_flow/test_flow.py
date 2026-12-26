"""Tests of flow.py (Lab 3). Run: make test (or python3 test_flow.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import gen  # noqa: E402
import flow as Fl  # noqa: E402

gen.seed(3)
gen.threads(1)

# 3.1 and 3.2
layer = Fl.AffineCoupling(torch.tensor([1, 0]), hidden=16)
x = torch.randn(50, 2)
y, ld = layer(x)
check(torch.allclose(y[:, 0], x[:, 0]), "the kept coordinate is unchanged")
jac = torch.autograd.functional.jacobian(lambda v: layer(v.unsqueeze(0))[0][0], x[0])
check(abs(ld[0].item() - math.log(abs(torch.det(jac).item()))) < 1e-5, "logdet = log |det Jacobian| (autograd)")
check(torch.allclose(layer.inverse(y), x, atol=1e-5), "inverse(forward(x)) = x")

# 3.3 and 3.4
flow = Fl.RealNVP(layers=4, hidden=16)
with torch.no_grad():
    for p in flow.parameters():
        p.zero_()                                    # every layer the identity: the density is N(0, I)
xs = torch.tensor([[0.0, 0.0], [1.0, 2.0]])
want = torch.distributions.MultivariateNormal(torch.zeros(2), torch.eye(2)).log_prob(xs)
check(torch.allclose(flow.log_prob(xs), want, atol=1e-5), "an identity flow has the density of N(0, I)")
flow = Fl.RealNVP(layers=4, hidden=16)
g = torch.Generator().manual_seed(0)
pts = flow.sample(20000, g)
grid = torch.stack(torch.meshgrid(torch.linspace(-8, 8, 321), torch.linspace(-8, 8, 321), indexing="ij"), -1)
with torch.no_grad():
    mass = flow.log_prob(grid.reshape(-1, 2)).exp().sum().item() * (16 / 320) ** 2
check(abs(mass - 1.0) < 0.02, "a random flow's density integrates to 1 (%.3f)" % mass)
check(pts.shape == (20000, 2), "sample gives (n, 2)")
with torch.no_grad():
    check(torch.allclose(flow.layers[0].inverse(flow.layers[0](pts[:5])[0]), pts[:5], atol=1e-5),
          "sample uses the inverses")

# 3.5
rng = np.random.default_rng(0)
a = rng.normal(size=(4000, 3))
check(abs(Fl.frechet(a, a)) < 1e-6, "FD of a set with itself is 0")
b = rng.normal(size=(4000, 3)) * 2 + 1
want = 3 * 1 + 3 * 1 + 3 * 4 - 2 * 3 * 2                # |m|^2 + tr C1 + tr C2 - 2 tr sqrt(C1 C2)
check(abs(Fl.frechet(a, b) - want) < 0.4, "FD of N(0, I) and N(1, 4 I) in 3-D is about 3")
check(abs(Fl.frechet(a, b) - gen.frechet(a, b)) < 1e-6, "same as the course's frechet")

# 3.6
real = rng.normal(size=(500, 2))
check(min(Fl.precision_recall(real, real + 1e-9, k=3)) > 0.99, "a copy has precision and recall 1")
half = real[real[:, 0] > 0]
p, r = Fl.precision_recall(real, half, k=3)
check(p > 0.95 and 0.35 < r < 0.7, "half the modes: precision high, recall about half (%.2f, %.2f)" % (p, r))
far = real + 10
p, r = Fl.precision_recall(real, far, k=3)
check(p == 0.0 and r == 0.0, "samples far away: precision and recall 0")

# 3.7
A = rng.normal(size=(7, 4))
B = rng.normal(size=(1200, 4))
want = np.array([np.linalg.norm(B - a, axis=1).min() for a in A])
check(np.allclose(Fl.nearest_distance(A, B, batch=3), want, atol=1e-4), "nearest distances, in batches")

report("test_flow")
