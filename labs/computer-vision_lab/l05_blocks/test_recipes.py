"""Tests of recipes.py (Lab 5). Run: make test (or python3 test_recipes.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import recipes as R  # noqa: E402

N = 8
x = torch.arange(N, dtype=torch.float32).view(N, 1, 1, 1).expand(N, 3, 20, 30).clone()   # image i is all i
y = torch.arange(N) * 10

# 5.5
lams = []
for s in range(30):
    torch.manual_seed(s)
    xm, ya, yb, lam = R.mixup(x, y, 0.2)
    lams.append(lam)
    perm = yb // 10
    ok = (isinstance(lam, float) and 0 <= lam <= 1 and torch.equal(ya, y) and sorted(perm.tolist()) == list(range(N))
          and torch.allclose(xm, lam * x + (1 - lam) * x[perm]))
    if not ok:
        break
check(ok, "mixup returns lam x + (1 - lam) x[perm], y, y[perm] and lam")
torch.manual_seed(1)
lam = torch.distributions.Beta(0.2, 0.2).sample().item()
perm = torch.randperm(N)
torch.manual_seed(1)
check(torch.equal(R.mixup(x, y, 0.2)[2], y[perm]), "lam first, then the permutation, from the global generator")
check(sum(min(v, 1 - v) < 0.1 for v in lams) > 15, "Beta(0.2, 0.2) keeps most mixes close to one image")

# 5.6
for s in range(30):
    torch.manual_seed(s)
    xm, ya, yb, lam = R.cutmix(x, y, 1.0)
    perm = yb // 10
    own = (xm == x).all(1)                     # (N, H, W): the pixels still from the first image
    other = (xm == x[perm]).all(1)
    same = perm == torch.arange(N)
    good = bool(((own | other).all()) and isinstance(lam, float) and torch.equal(ya, y))
    for i in range(N):
        if not same[i]:
            good = good and abs(own[i].float().mean().item() - lam) < 1e-6
    if not good:
        break
check(good, "CutMix: every pixel from one of the two images, and lam = the share of the first")
torch.manual_seed(2)
lam0 = torch.distributions.Beta(1.0, 1.0).sample().item()
perm = torch.randperm(N)
r = (1 - lam0) ** 0.5
h, w = int(20 * r), int(30 * r)
cy, cx = int(torch.randint(20, (1,))), int(torch.randint(30, (1,)))
y0, y1, x0, x1 = max(cy - h // 2, 0), min(cy + h // 2, 20), max(cx - w // 2, 0), min(cx + w // 2, 30)
torch.manual_seed(2)
xm, _, _, lam = R.cutmix(x, y, 1.0)
check(abs(lam - (1 - (y1 - y0) * (x1 - x0) / 600)) < 1e-9, "the rectangle drawn in the order of the docstring")
check(torch.equal(x, torch.arange(N, dtype=torch.float32).view(N, 1, 1, 1).expand(N, 3, 20, 30)),
      "the input batch is not changed")

# 5.7
torch.manual_seed(3)
logits = torch.randn(16, 7) * 3
t = torch.randint(7, (16,))
for eps in (0.0, 0.1, 0.3):
    check(torch.allclose(R.smoothed_ce(logits, t, eps), F.cross_entropy(logits, t, label_smoothing=eps), atol=1e-6),
          "equal to F.cross_entropy(label_smoothing=%.1f)" % eps)
big = torch.zeros(1, 5)
big[0, 2] = 50.0
check(R.smoothed_ce(big, torch.tensor([2]), 0.1) > 1.0,
      "smoothing punishes an over-confident correct answer (no loss near 0)")

report("test_recipes")
