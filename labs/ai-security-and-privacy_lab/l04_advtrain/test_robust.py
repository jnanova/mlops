"""Tests of robust.py (Lab 4). Run: make test (or python3 test_robust.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import sec  # noqa: E402
import robust as R  # noqa: E402

sec.seed(4)
sec.threads(1)
g = torch.Generator().manual_seed(4)
x = torch.rand(64, 1, 28, 28, generator=g)
y = torch.randint(0, 10, (64,), generator=g)

# 4.1
m = sec.Net(c1=4, c2=8, hidden=16)
before = [p.detach().clone() for p in m.parameters()]
opt = torch.optim.Adam(m.parameters(), lr=1e-2)
loss = R.pgd_train_epoch(m, opt, x, y, 0.1, 0.05, 2, batch=32, gen=g)
check(isinstance(loss, float) and loss > 0, "the epoch returns its mean loss")
check(any((a - b).abs().max() > 0 for a, b in zip(before, m.parameters())), "the weights changed")
check(not m.training, "the model is left in evaluation mode")

# 4.2
m2 = sec.Net(c1=4, c2=8, hidden=16).eval()
ce = F.cross_entropy(m2(x), y)
check(abs(R.trades_loss(m2, x, y, 0.1, 0.02, 3, beta=0.0, gen=g).item() - ce.item()) < 1e-5,
      "beta 0: the cross-entropy")
check(abs(R.trades_loss(m2, x, y, 0.0, 0.02, 3, beta=6.0, gen=g).item() - ce.item()) < 1e-3, "eps 0: no divergence")
tl = R.trades_loss(m2, x, y, 0.2, 0.05, 5, beta=6.0, gen=g)
check(tl.item() > ce.item(), "with a budget the divergence adds to the loss")
tl.backward()
check(all(p.grad is not None for p in m2.parameters()), "the loss can be differentiated with respect to the weights")

# 4.3 and 4.4
q = R.Quantise(m2, levels=4)
xr = torch.round(x * 3) / 3
check(torch.allclose(q(x), m2(xr)), "the defence classifies the rounded image")
xx = x.clone().requires_grad_(True)
q(xx).sum().backward()
check(xx.grad is None or xx.grad.abs().max().item() == 0, "rounding gives no gradient")
xb = x.clone().requires_grad_(True)
out = R.bpda_quantise(xb, 4)
check(torch.allclose(out, xr), "BPDA: the rounded value on the way forward")
out.sum().backward()
check(torch.allclose(xb.grad, torch.ones_like(x)), "BPDA: the identity's gradient on the way back")
qb = R.Quantise(m2, levels=4, bpda=True)
check(torch.allclose(qb(x), m2(xr)), "the BPDA model gives the same outputs")

# 4.5
good = dict(clean=0.8, pgd={10: 0.60, 100: 0.59}, noise=0.78, transfer=0.70, large_eps=0.0)
check_eq(R.sanity(good), [], "an honest evaluation raises no warning")
bad = dict(clean=0.9, pgd={10: 0.85, 100: 0.80}, noise=0.70, transfer=0.30, large_eps=0.60)
w = R.sanity(bad)
check_eq(len(w), 4, "a masking defence raises all four warnings")
check(w[0].startswith("more PGD steps") and w[3].startswith("accuracy at a very large"), "in the order given")
report("test_robust")
