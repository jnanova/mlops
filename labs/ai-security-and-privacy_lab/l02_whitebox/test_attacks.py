"""Tests of attacks.py (Lab 2). Run: make test (or python3 test_attacks.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import sec  # noqa: E402
import attacks as A  # noqa: E402

sec.seed(2)
sec.threads(1)
g = torch.Generator().manual_seed(0)


class Linear2(torch.nn.Module):
    """Two live classes: z0 = w0 . x + b0, z1 = w1 . x; the other eight logits are -100."""

    def __init__(self, w0, w1, b0):
        super().__init__()
        self.w0, self.w1, self.b0 = w0.flatten(), w1.flatten(), b0

    def forward(self, x):
        f = x.flatten(1)
        out = torch.full((x.shape[0], 10), -100.0)
        out[:, 0] = f @ self.w0 + self.b0
        out[:, 1] = f @ self.w1
        return out


w0 = torch.randn(784, generator=g) * 0.05
w1 = torch.randn(784, generator=g) * 0.05
x = torch.full((1, 1, 28, 28), 0.5)
b0 = 2.0 - (x.flatten() @ (w0 - w1)).item()            # margin of class 0 over class 1 is exactly 2 at x
lin = Linear2(w0, w1, b0)
y = torch.tensor([0])
l1 = (w1 - w0).abs().sum().item()                     # L-infinity: the margin falls by eps * ||w1 - w0||_1 at most
l2 = (w1 - w0).norm().item()

# 2.1
xa = A.fgsm(lin, x, y, 0.01)
check(torch.allclose((xa - x).abs(), torch.full_like(x, 0.01), atol=1e-6), "FGSM moves every pixel by eps")
want = 2.0 - 0.01 * l1
z = lin(xa)
check(abs((z[0, 0] - z[0, 1]).item() - want) < 1e-3, "on a linear model FGSM lowers the margin by eps ||w1 - w0||_1")
check(A.fgsm(lin, torch.ones_like(x), y, 0.2).max() <= 1.0, "pixels stay in [0, 1]")

# 2.2
far = x + torch.randn(x.shape, generator=g)
p = A.project(far, x, 0.05, "linf")
check((p - x).abs().max() <= 0.05 + 1e-7 and p.min() >= 0 and p.max() <= 1,
      "L-inf projection: in the box and in [0, 1]")
p2 = A.project(x + 0.001 * torch.ones_like(x), x, 0.05, "linf")
check(torch.allclose(p2, x + 0.001), "a point already inside is not moved")
q = A.project(x + 0.01 * torch.randn(x.shape, generator=g), x, 0.1, "l2")
check(abs((q - x).norm().item() - min(0.1, (q - x).norm().item())) < 1e-6 and (q - x).norm() <= 0.1 + 1e-6,
      "L2 projection: length at most eps")
two = torch.cat([x, x])
pp = A.project(two + 1.0, two, torch.tensor([0.1, 0.3]), "linf")
check(abs((pp[0] - x[0]).max().item() - 0.1) < 1e-6 and abs((pp[1] - x[0]).max().item() - 0.3) < 1e-6,
      "one budget per image")

# 2.3
zz = torch.tensor([[3.0, 1.0, 2.5, 0, 0, 0, 0, 0, 0, 0]])
check(abs(A.margin_loss(zz, torch.tensor([0])).item() - (-0.5)) < 1e-6, "untargeted margin: max other - true")
check(abs(A.margin_loss(zz, torch.tensor([0]), torch.tensor([2])).item() - (-0.5)) < 1e-6,
      "targeted margin: target - best other")
check(abs(A.margin_loss(zz, torch.tensor([1])).item() - 2.0) < 1e-6, "positive when misclassified")

# 2.4
need = 2.0 / l1                                       # the smallest L-inf budget that flips x
xa = A.pgd(lin, x, y, need * 1.2, need * 1.2 / 4, 10, gen=g)
check(lin(xa).argmax(1).item() == 1, "PGD flips the image with a budget 20% above the smallest")
xa = A.pgd(lin, x, y, need * 0.8, need * 0.8 / 4, 20, gen=g)
check(lin(xa).argmax(1).item() == 0 and (xa - x).abs().max() <= need * 0.8 + 1e-6,
      "and cannot below it, staying in budget")
needl2 = 2.0 / l2
xa = A.pgd(lin, x, y, needl2 * 1.2, needl2 * 1.2 / 4, 10, norm="l2", gen=g)
check(lin(xa).argmax(1).item() == 1 and (xa - x).norm() <= needl2 * 1.2 + 1e-5,
      "L2 PGD flips it within its L2 budget")
xa = A.pgd(lin, x, y, need * 1.2, need * 1.2 / 4, 10, loss="margin", target=torch.tensor([1]), gen=g)
check(lin(xa).argmax(1).item() == 1, "a targeted attack reaches the target class")

# 2.5
ident = lambda m, xb, yb: xb  # noqa: E731
xs = torch.cat([x, x, x])
ys = torch.tensor([0, 1, 0])
check(abs(A.robust_accuracy(lin, xs, ys, ident) - 2 / 3) < 1e-9, "with no attack, robust accuracy is accuracy")

# 2.6
atk = lambda m, xb, yb, e: A.pgd(m, xb, yb, e, e / 4, 10, gen=g)  # noqa: E731
e = A.smallest_eps(lin, xs, ys, atk, hi=0.5, iters=10)
check(abs(e[0].item() - need) < 0.5 / 2 ** 10 + 1e-4, "bisection finds the smallest budget of a linear model")
check(e[1].item() == 0.0, "an image already misclassified needs no budget")
check(A.smallest_eps(lin, x, y, atk, hi=need / 2, iters=4)[0].item() == float("inf"), "inf when even hi fails")
report("test_attacks")
