"""Tests of blackbox.py (Lab 3). Run: make test (or python3 test_blackbox.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import sec  # noqa: E402
import blackbox as BB  # noqa: E402

sec.seed(3)
sec.threads(1)
g = torch.Generator().manual_seed(3)


class Linear2(torch.nn.Module):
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
w1 = w0 + torch.randn(784, generator=g) * 0.05 + 0.02     # mostly, not always, larger: all +1 is a start for RayS
x = torch.full((1, 1, 28, 28), 0.5)
b0 = 2.0 - (x.flatten() @ (w0 - w1)).item()
lin = Linear2(w0, w1, b0)
y = torch.tensor([0])
need = 2.0 / (w1 - w0).abs().sum().item()             # the smallest L-inf budget that flips x
score = lambda xb: torch.softmax(lin(xb), 1)  # noqa: E731
label = lambda xb: int(lin(xb.unsqueeze(0) if xb.dim() == 3 else xb).argmax(1)[0])  # noqa: E731

# 3.1
xa = BB.mi_fgsm(lin, x, y, need * 1.2, steps=10)
check((xa - x).abs().max() <= need * 1.2 + 1e-6, "MI-FGSM stays within its budget")
check(lin(xa).argmax(1).item() == 1, "and flips a linear model above the smallest budget")
# 3.2
z = torch.tensor([[2.0, 0.5, -1.0, 0, 0, 0, 0, 0, 0, 0]])
m = BB.margin_from_probs(torch.softmax(z, 1), torch.tensor([0]))
check(abs(m.item() - 1.5) < 1e-5, "the margin from probabilities is the logit margin")
check(torch.isfinite(BB.margin_from_probs(torch.tensor([[1.0] + [0.0] * 9]), torch.tensor([0]))).all(),
      "zeros handled")
# 3.3
est, q = BB.nes_grad(score, x, y, 0.01, 200, g)
true = (w0 - w1).view_as(x)                           # the margin z0 - z1 has gradient w0 - w1
cos = torch.nn.functional.cosine_similarity(est.flatten(), true.flatten(), dim=0).item()
check(q == 400, "2n queries for n antithetic pairs")
check(cos > 0.3, "the NES estimate points along the true gradient (cosine %.2f)" % cos)
# 3.4
xa, qq, ok = BB.nes_attack(score, x, y, need * 3, need * 3 / 10, 30, sigma=0.01, n=50, gen=g)
check(bool(ok[0]) and lin(xa).argmax(1).item() == 1, "the NES attack flips a linear model")
check((xa - x).abs().max() <= need * 3 + 1e-6, "within its budget")
check(0 < qq[0].item() < 30 * 101 + 1, "queries counted, and it stops when it succeeds")
xa, qq, ok = BB.nes_attack(score, x, y, need * 0.5, need * 0.1, 3, sigma=0.01, n=10, gen=g)
check(not bool(ok[0]) and qq[0].item() == 3 * 21 + 1, "a failed attack uses every step's queries (3 x 21 + 1)")
# 3.5
d = torch.sign(w1 - w0).view(1, 28, 28)
r, q = BB.boundary_radius(label, x[0], 0, d, 1.0, tol=1e-4)
check(abs(r - need) < 2e-4 and q > 5, "bisection along the best direction finds the smallest budget")
check(BB.boundary_radius(label, x[0], 0, d, need / 2)[0] == float("inf"), "inf when r_hi keeps the label")
# 3.6
adv, r, q = BB.rays(label, x[0], 0, budget=3000, r_max=0.5, tol=1e-4)
check(adv is not None and label(adv) == 1 and q <= 3000 + 20, "RayS finds an adversarial image within its budget")
check(need - 1e-4 <= r <= 1.3 * need,
      "close to the smallest L-inf budget of a linear model (%.4f vs %.4f)" % (r, need))
# 3.7
det = BB.QueryDetector(window=100, k=5, threshold=0.5)
base = torch.rand(1, 28, 28, generator=g)
flags = [det.check((base + 0.01 * torch.randn(base.shape, generator=g)).clamp(0, 1)) for _ in range(10)]
check(flags[:5] == [False] * 5 and all(flags[5:]), "near-copies are flagged once k of them are stored")
det2 = BB.QueryDetector(window=100, k=5, threshold=0.5)
check(not any(det2.check(torch.rand(1, 28, 28, generator=g)) for _ in range(20)), "unrelated images are not flagged")
report("test_blackbox")
