"""Tests of samplers.py (Lab 5). Run: make test (or python3 test_samplers.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import gen  # noqa: E402
import samplers as S  # noqa: E402

gen.seed(5)
gen.threads(1)
x0 = torch.randn(6, 1, 4, 4)
eps = torch.randn(6, 1, 4, 4)
t = torch.rand(6) * 0.9 + 0.05
xt = (1 - t.view(-1, 1, 1, 1)) * x0 + t.view(-1, 1, 1, 1) * eps
v = eps - x0

# 5.1 and 5.2
a, b = S.predictions(v, xt, t)
check(torch.allclose(a, x0, atol=1e-5) and torch.allclose(b, eps, atol=1e-5), "the true velocity gives x0 and eps")
a2, _ = S.predictions(v[:1], xt[:1], float(t[0]))
check(torch.allclose(a2, x0[:1], atol=1e-5), "a single number for t works too")
check(torch.allclose(S.score(v, xt, t), -eps / t.view(-1, 1, 1, 1), atol=1e-4), "score = -eps / t")
# the score of N(0, (1 - t)^2 s^2 + t^2) for x0 ~ N(0, s^2), against the formula from the exact velocity
s2, tt = 0.25, 0.4
var = (1 - tt) ** 2 * s2 + tt ** 2
xs = torch.linspace(-2, 2, 9).view(-1, 1)
x0_mean = xs * (1 - tt) * s2 / var                          # E[x0 | x_t] for Gaussians
v_exact = (xs - (1 - tt) * x0_mean) / tt - x0_mean          # E[eps - x0 | x_t]
check(torch.allclose(S.score(v_exact, xs, tt), -xs / var, atol=1e-5), "Gaussian case: score = -x / var")

# 5.3
ts = S.time_grid(4)
check(torch.allclose(ts, torch.tensor([1.0, 0.75, 0.5, 0.25, 0.0])), "uniform grid of 4 steps")
ts3 = S.time_grid(4, shift=3.0)
check(abs(ts3[0].item() - 1) < 1e-6 and ts3[-1].item() == 0 and abs(ts3[2].item() - 0.75) < 1e-6,
      "shift 3 maps u = 0.5 to 0.75")


class Exact(torch.nn.Module):                                # x0 ~ N(0, s2 I): the exact velocity field
    def forward(self, x, t, y=None):
        tt = t.view(-1, *([1] * (x.dim() - 1)))
        var = (1 - tt) ** 2 * s2 + tt ** 2
        m = x * (1 - tt) * s2 / var
        return (x - (1 - tt) * m) / tt.clamp(min=1e-6) - m


g = torch.Generator().manual_seed(0)
noise = torch.randn(20000, 1, generator=g)
# 5.4 and 5.5
out = S.euler(Exact(), noise, None, S.time_grid(200))
check(abs(out.std().item() - 0.5) < 0.02, "Euler with 200 steps carries N(0, 1) to N(0, 0.25) (sd %.3f)"
      % out.std().item())
net = S.count_nfe(Exact())
out_h = S.heun(net, noise, None, S.time_grid(10))
check(abs(out_h.std().item() - 0.5) < 0.01 and net.calls == 19, "Heun, 10 steps: sd 0.5 with 19 evaluations")
e10 = abs(S.euler(Exact(), noise, None, S.time_grid(10)).std().item() - 0.5)
check(abs(out_h.std().item() - 0.5) < e10, "Heun is more accurate than Euler for the same steps")

# 5.6 and 5.7
x0h, eh = torch.randn(3, 2), torch.randn(3, 2)
z = torch.randn(3, 2)
check(torch.allclose(S.ddim_step(x0h, eh, 0.5, 0.3, z, 0.0), 0.7 * x0h + 0.3 * eh), "eta = 0 keeps eps_hat")
check(torch.allclose(S.ddim_step(x0h, eh, 1.0, 0.3, z, 1.0), 0.7 * x0h + 0.3 * z), "from t = 1, eta = 1: fresh noise")
r = 0.5 / 0.7
c = (0.3 * (0.25 - r * r * 0.09) ** 0.5 / 0.5)
check(torch.allclose(S.ddim_step(x0h, eh, 0.5, 0.3, z, 1.0), 0.7 * x0h + (0.09 - c * c) ** 0.5 * eh + c * z,
                     atol=1e-6), "eta = 1: the posterior's noise c z and sqrt(s^2 - c^2) of eps_hat")
ts = S.time_grid(25)
check(torch.allclose(S.stochastic(Exact(), noise[:50], None, ts, 0.0, g), S.euler(Exact(), noise[:50], None, ts),
                     atol=1e-5), "eta = 0 is the Euler sampler on the straight path")
out_s = S.stochastic(Exact(), noise, None, S.time_grid(100), 1.0, torch.Generator().manual_seed(2))
check(abs(out_s.std().item() - 0.5) < 0.03, "eta = 1 reaches the same distribution (sd %.3f)" % out_s.std().item())

report("test_samplers")
