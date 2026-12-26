"""Tests of dpsgd.py (Lab 12). Run: make test (or python3 test_dpsgd.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report, step  # noqa: E402
import sec  # noqa: E402
import dpsgd as D  # noqa: E402

sec.seed(12)
sec.threads(1)
torch.manual_seed(0)
model = torch.nn.Sequential(torch.nn.Linear(5, 4), torch.nn.Tanh(), torch.nn.Linear(4, 3))
x = torch.randn(6, 5)
y = torch.tensor([0, 1, 2, 0, 1, 2])
mean = torch.autograd.grad(F.cross_entropy(model(x), y), model[2].bias)[0]
with step("12.1"):
    g1 = D.per_example_grads(model, x, y)
    check(set(g1) == {"0.weight", "0.bias", "2.weight", "2.bias"} and g1["0.weight"].shape == (6, 4, 5), "shapes")
    loss = F.cross_entropy(model(x[3:4]), y[3:4])
    w = torch.autograd.grad(loss, model[0].weight)[0]
    check(torch.allclose(g1["0.weight"][3], w, atol=1e-6), "example 3's gradient")
    check(torch.allclose(g1["2.bias"].mean(0), mean, atol=1e-6), "they average to the batch gradient")
g = {k: [] for k, _ in model.named_parameters()}   # the per-example gradients the slow way, one backward pass each,
for i in range(len(x)):                            # so that steps 12.2 and 12.3 need not wait for 12.1
    gi = torch.autograd.grad(F.cross_entropy(model(x[i:i + 1]), y[i:i + 1]), list(model.parameters()))
    for (k, _), v in zip(model.named_parameters(), gi):
        g[k].append(v)
g = {k: torch.stack(v) for k, v in g.items()}
with step("12.2"):
    s, norms = D.clip_and_noise(g, 1e9, 0.0, torch.Generator().manual_seed(0))
    check(torch.allclose(s["0.bias"], g["0.bias"].sum(0)), "a huge C and no noise: the plain sum")
    full = torch.sqrt(sum((v.flatten(1) ** 2).sum(1) for v in g.values()))
    check(torch.allclose(norms, full), "the norms before clipping")
    s, _ = D.clip_and_noise(g, 0.01, 0.0, torch.Generator().manual_seed(0))
    tot = torch.sqrt(sum((v ** 2).sum() for v in s.values()))
    check(tot <= 6 * 0.01 + 1e-6, "each example adds at most C")
    one = {k: v[:1] * 0 for k, v in g.items()}
    s, _ = D.clip_and_noise(one, 2.0, 3.0, torch.Generator().manual_seed(0))
    allv = torch.cat([v.flatten() for v in s.values()])
    check(abs(allv.std().item() - 6.0) < 2.5 and abs(allv.mean().item()) < 3, "noise of sd sigma * C")
with step("12.3"):
    before = model[2].bias.detach().clone()
    D.dp_step(model, x, y, C=1e9, sigma=0.0, lr=0.5, expected=6, gen=torch.Generator().manual_seed(0))
    check(torch.allclose(model[2].bias, before - 0.5 * mean, atol=1e-6), "no clipping, no noise: plain SGD")
    n0 = D.dp_step(model, x[:0], y[:0], C=1.0, sigma=1.0, lr=0.1, expected=6, gen=torch.Generator().manual_seed(1))
    check(len(n0) == 0 and not torch.allclose(model[2].bias, before - 0.5 * mean), "an empty batch adds noise")
with step("12.4"):
    check(abs(D.rdp_sgm(1.0, 2.0, 4) - 4 / 8) < 1e-12, "q = 1: the Gaussian mechanism")
    check(D.rdp_sgm(0.01, 1.0, 8) < D.rdp_sgm(0.1, 1.0, 8) < D.rdp_sgm(1.0, 1.0, 8), "subsampling helps")
    a2 = math.log((1 - 0.1) ** 2 + 2 * 0.9 * 0.1 + 0.01 * math.exp(1.0))
    check(abs(D.rdp_sgm(0.1, 1.0, 2) - a2) < 1e-12, "alpha = 2 by hand")
    check(math.isfinite(D.rdp_sgm(0.01, 0.8, 256)), "no overflow at alpha 256")
    check(D.rdp_sgm(0.1, 0.0, 4) == math.inf, "no noise: no privacy")
with step("12.5"):
    e, a = D.eps_from_rdp([0.5 * x for x in range(2, 6)], list(range(2, 6)), 1e-5)
    want = min(0.5 * a + math.log((a - 1) / a) - (math.log(1e-5) + math.log(a)) / (a - 1) for a in range(2, 6))
    check(abs(e - want) < 1e-12 and a == 5, "the best order")
    check(abs(D.epsilon(1.0, 1.0, 1, 1e-5) - D.epsilon(1.0, 1.0, 1, 1e-5)) == 0, "repeatable")
    # Abadi et al. (2016): q = 0.01, sigma = 4, 10,000 steps, delta = 1e-5 gives epsilon about 1.26 (moments
    # accountant); the RDP accountant gives a little less
    e2 = D.epsilon(0.01, 4.0, 10000, 1e-5)
    check(0.8 < e2 < 1.3, "Abadi et al.'s example (%.2f)" % e2)
with step("12.6"):
    s = D.noise_for_eps(3.0, 0.02, 2000, 1e-5)
    check(D.epsilon(0.02, s, 2000, 1e-5) <= 3.0 + 1e-9 and D.epsilon(0.02, s * 0.99, 2000, 1e-5) > 3.0,
          "the smallest sigma (%.3f)" % s)
with step("12.7"):
    check_eq(D.eps_lower_bound(50, 100, 50, 100, 1e-5), 0.0, "a coin flip proves nothing")
    lb = D.eps_lower_bound(0, 1000, 0, 1000, 1e-5)
    check(5 < lb < 7.5, "a perfect test on 1,000 + 1,000 models proves about 6 (%.2f)" % lb)
    check(D.eps_lower_bound(0, 100, 0, 100, 1e-5) < lb, "fewer models prove less")
report("dpsgd")
