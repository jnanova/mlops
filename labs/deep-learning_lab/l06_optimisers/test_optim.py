"""Tests of optim.py (Lab 6). Run: make test (or python3 test_optim.py)."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader, TensorDataset  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import optim as O  # noqa: E402

torch.manual_seed(0)
X = torch.randn(64, 10)
Y = torch.randint(0, 3, (64,))


def model():
    torch.manual_seed(1)
    return nn.Sequential(nn.Linear(10, 16), nn.Tanh(), nn.Linear(16, 3))


def run(make_opt, steps=25):
    m = model()
    opt = make_opt(m.parameters())
    for _ in range(steps):
        loss = nn.functional.cross_entropy(m(X), Y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return [p.detach() for p in m.parameters()]


def same(a, b, tol=1e-6):
    return all(torch.allclose(u, v, atol=tol) for u, v in zip(a, b))


# 6.1, 6.2
check(same(run(lambda p: O.SGDMomentum(p, lr=0.1, momentum=0.9)), run(lambda p: torch.optim.SGD(p, lr=0.1, momentum=0.9))),
      "SGDMomentum = torch.optim.SGD")
check(same(run(lambda p: O.SGDMomentum(p, lr=0.1, momentum=0.9, weight_decay=0.01)),
           run(lambda p: torch.optim.SGD(p, lr=0.1, momentum=0.9, weight_decay=0.01))), "also with weight decay")
check(same(run(lambda p: O.AdamW(p, lr=0.01, weight_decay=0.1)), run(lambda p: torch.optim.AdamW(p, lr=0.01, weight_decay=0.1))),
      "AdamW = torch.optim.AdamW")
check(same(run(lambda p: O.AdamW(p, lr=0.01, weight_decay=0.0)), run(lambda p: torch.optim.Adam(p, lr=0.01))),
      "AdamW without decay = Adam")

# 6.3
dl_ = DataLoader(TensorDataset(X, Y), batch_size=16, shuffle=True, generator=torch.Generator().manual_seed(0))
m = model()
w0 = [p.detach().clone() for p in m.parameters()]
lrs, losses = O.lr_range_test(m, dl_, 1e-4, 10.0, steps=60)
check(len(lrs) == len(losses) and 10 <= len(lrs) <= 60, "one loss for each learning rate tried")
check(abs(lrs[0] - 1e-4) < 1e-12 and all(b > a for a, b in zip(lrs, lrs[1:])), "the rates grow from lr_min")
check(abs(lrs[1] / lrs[0] - (1e5) ** (1 / 59)) < 1e-9, "geometrically")
check(same(w0, [p.detach() for p in m.parameters()], 0), "the model itself is not trained")

# 6.4
f = [O.warmup_cosine(s, 10, 110) for s in range(120)]
check(abs(f[0] - 0.1) < 1e-12 and abs(f[9] - 1.0) < 1e-12, "warm-up: 0.1, 0.2, ..., 1")
check(abs(f[10] - 1.0) < 1e-12 and abs(f[60] - 0.5) < 1e-12 and f[109] < 0.001 and f[115] == 0, "cosine down to 0")
check(all(b <= a for a, b in zip(f[10:], f[11:])), "never rises after the warm-up")
sched_m = nn.Linear(2, 2)
opt = torch.optim.SGD(sched_m.parameters(), lr=0.5)
sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: O.warmup_cosine(s, 4, 20))
check(abs(opt.param_groups[0]["lr"] - 0.125) < 1e-12, "with LambdaLR: the first step at lr 0.5 / 4")

# 6.5
m1, m2 = model(), model()
for mm in (m1, m2):
    nn.functional.cross_entropy(mm(X * 50), Y).backward()
n1 = O.clip_by_norm(list(m1.parameters()), 1.0)
n2 = float(torch.nn.utils.clip_grad_norm_(m2.parameters(), 1.0))
check(abs(n1 - n2) / n2 < 1e-5, "the same norm as clip_grad_norm_")
check(all(torch.allclose(a.grad, b.grad, atol=1e-6) for a, b in zip(m1.parameters(), m2.parameters())),
      "the same clipped gradients")
check(abs(math.sqrt(sum(float((p.grad ** 2).sum()) for p in m1.parameters())) - 1.0) < 1e-4, "now of norm 1")

# 6.6
m = model()
g4 = O.accumulated_grads(m, X, Y, 4)
m.zero_grad()
nn.functional.cross_entropy(m(X), Y).backward()
check(all(torch.allclose(a, p.grad, atol=1e-6) for a, p in zip(g4, m.parameters())), "4 micro-batches = 1 batch")

# 6.7
m = model()
opt = torch.optim.SGD(m.parameters(), lr=0.1)
l1 = O.train_epoch_bf16(m, dl_, opt, torch.device("cpu"))
check(isinstance(l1, float) and all(p.dtype == torch.float32 for p in m.parameters()),
      "the weights stay float32")
l2 = O.train_epoch_bf16(m, dl_, opt, torch.device("cpu"))
check(l2 < l1, "and the loss falls")
report("test_optim")
