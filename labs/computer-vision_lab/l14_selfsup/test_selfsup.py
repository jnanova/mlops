"""Tests of selfsup.py (Lab 14). Run: make test (or python3 test_selfsup.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import selfsup as Ss  # noqa: E402

torch.manual_seed(14)

# 14.1
img = torch.rand(3, 90, 120)
torch.manual_seed(1)
a, b = Ss.two_views(img, 48)
check(a.shape == (3, 48, 48) and b.shape == (3, 48, 48), "two views of size x size")
check(not torch.allclose(a, b), "the two views differ")
check(min(a.min(), b.min()) >= 0 and max(a.max(), b.max()) <= 1, "values stay in [0, 1]")
torch.manual_seed(1)
a2, b2 = Ss.two_views(img, 48)
check(torch.equal(a, a2) and torch.equal(b, b2), "the global generator: the same seed, the same views")

# 14.2
z1, z2 = torch.randn(6, 8), torch.randn(6, 8)
Z = F.normalize(torch.cat([z1, z2]), dim=1)
tau, N, tot = 0.3, 6, 0.0
for i in range(2 * N):
    j = i + N if i < N else i - N
    sims = [(Z[i] @ Z[k]).item() / tau for k in range(2 * N) if k != i]
    tot += -((Z[i] @ Z[j]).item() / tau - math.log(sum(math.exp(s) for s in sims)))
check(abs(Ss.nt_xent(z1, z2, tau).item() - tot / (2 * N)) < 1e-5, "the loss, by a loop over the 2N rows")
check(abs(Ss.nt_xent(z1, z2, tau).item() - Ss.nt_xent(z2, z1, tau).item()) < 1e-5, "symmetric in the two views")
e = torch.eye(8)[:6] * 5
check(Ss.nt_xent(e, e, 0.1) < 0.01, "partners equal and others orthogonal: near 0")
check(Ss.nt_xent(e, e.roll(1, 0), 0.1) > 5, "partners swapped for strangers: a large loss")

# 14.3
centres = torch.randn(4, 16) * 3
ytr = torch.arange(200) % 4
Xtr = centres[ytr] + torch.randn(200, 16)
yte = torch.arange(40) % 4
Xte = centres[yte] + torch.randn(40, 16)
check((Ss.knn_predict(Xtr, ytr, Xte, 10) == yte).float().mean() > 0.95, "clusters: nearly all right")
pts = torch.tensor([[1.0, 0.0], [0.0, 1.0], [0.9, 0.1]])
check_eq(Ss.knn_predict(pts[:2], torch.tensor([0, 1]), pts[2:], 1).tolist(), [0], "k = 1: the nearest by cosine")
check_eq(Ss.knn_predict(torch.tensor([[1.0, 0.0], [0.8, 0.6], [0.8, 0.6]]), torch.tensor([0, 1, 1]),
                        torch.tensor([[1.0, 0.05]]), 3, T=0.01).tolist(), [0],
         "a sharp temperature: one very close neighbour outweighs two farther ones")

# 14.4
E = torch.tensor([[1.0, 0.0], [0.99, 0.1], [0.0, 1.0], [0.1, 0.99], [0.6, 0.8]])
y = torch.tensor([0, 0, 1, 1, 0])
r = Ss.recall_at_k(E, y, (1, 2, 3))
check(abs(r[1] - 4 / 5) < 1e-6 and abs(r[2] - 4 / 5) < 1e-6, "recall@1 and @2: the last item finds two strangers first")
check(abs(r[3] - 1.0) < 1e-6, "recall@3: everyone finds a friend")
check(Ss.recall_at_k(E * 7, y, (1,))[1] == r[1], "only directions matter")

# 14.5
E = torch.randn(12, 6)
y = torch.arange(12) % 3
En = F.normalize(E, dim=1)
d = torch.cdist(En, En)
hard, every = [], []
for a in range(12):
    dp = max(d[a, p].item() for p in range(12) if y[p] == y[a] and p != a)
    dn = min(d[a, q].item() for q in range(12) if y[q] != y[a])
    hard.append(max(0.0, dp - dn + 0.3))
    for p in range(12):
        for q in range(12):
            if y[p] == y[a] and p != a and y[q] != y[a]:
                every.append(max(0.0, d[a, p].item() - d[a, q].item() + 0.3))
active = sum(v > 0 for v in every)
check(abs(Ss.triplet_loss(E, y, 0.3, "hard").item() - sum(hard) / 12) < 1e-5, "batch hard: the hardest pairs, by a loop")
check(abs(Ss.triplet_loss(E, y, 0.3, "all").item() - sum(every) / active) < 1e-5,
      "batch all: %d triplets, the sum over the %d active ones, by a loop" % (len(every), active))
check(abs(Ss.triplet_loss(E, y, 0.3).item() - sum(every) / active) < 1e-5, "mining=\"all\" is the default")
far = torch.eye(3).repeat_interleave(4, 0)
yf = torch.arange(3).repeat_interleave(4)
check(Ss.triplet_loss(far, yf, 0.5, "hard") == 0 and Ss.triplet_loss(far, yf, 0.5, "all") == 0,
      "classes far apart: no loss, and no division by zero")
same_point = torch.ones(12, 6)
check(abs(Ss.triplet_loss(same_point, y, 0.3, "hard").item() - 0.3) < 1e-5
      and abs(Ss.triplet_loss(same_point, y, 0.3, "all").item() - 0.3) < 1e-5, "everything at one point: the margin")
for mining in ("all", "hard"):
    Eg = E.clone().requires_grad_(True)
    Ss.triplet_loss(Eg, y, 0.3, mining).backward()
    check(Eg.grad.abs().sum() > 0 and torch.isfinite(Eg.grad).all(), "gradients flow (%s)" % mining)

report("test_selfsup")
