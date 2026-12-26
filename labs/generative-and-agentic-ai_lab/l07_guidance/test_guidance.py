"""Tests of guidance.py (Lab 7). Run: make test (or python3 test_guidance.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import gen  # noqa: E402
import guidance as G  # noqa: E402

gen.seed(7)
gen.threads(1)


class Fake(torch.nn.Module):                     # v = class number (10 for none), and counts its calls
    def __init__(self):
        super().__init__()
        self.calls = 0

    def forward(self, x, t, y):
        self.calls += 1
        return torch.ones_like(x) * y.float().view(-1, 1, 1, 1)


# 7.1
net = Fake()
x = torch.zeros(3, 1, 28, 28)
v = G.cfg_velocity(net, x, 0.5, torch.tensor([2, 4, 6]), 3.0)
check(net.calls == 1, "one call of the network for both halves")
check(torch.allclose(v[:, 0, 0, 0], torch.tensor([10 + 3 * (2 - 10.0), 10 + 3 * (4 - 10.0), 10 + 3 * (6 - 10.0)])),
      "v_none + w (v_y - v_none)")
v = G.cfg_velocity(Fake(), x, 0.5, torch.tensor([2]).repeat(3), 2.0, neg=torch.tensor([5, 5, 5]))
check(torch.allclose(v[:, 0, 0, 0], torch.tensor([5 + 2 * (2 - 5.0)] * 3)), "a negative class replaces 'no class'")
v1 = G.cfg_velocity(Fake(), x, 0.5, torch.tensor([7, 1, 0]), 1.0)
check(torch.allclose(v1[:, 0, 0, 0], torch.tensor([7.0, 1.0, 0.0])), "w = 1 is the conditional velocity")

# 7.2
out = G.sample(Fake(), torch.tensor([3, 3]), 1.0, steps=4, gen=torch.Generator().manual_seed(0))
g = torch.Generator().manual_seed(0)
want = torch.randn(2, 1, 28, 28, generator=g) - 3.0           # constant velocity 3 for time 1: x1 - 3
check(out.shape == (2, 1, 28, 28) and torch.allclose(out, want, atol=1e-5), "Euler from t = 1 to 0")

# 7.3 and 7.4
clf = gen.load_classifier()
xte, yte = gen.fashion("test")
acc = G.class_accuracy(xte[:500], yte[:500], clf)
check(0.85 < acc <= 1.0, "the classifier is right on most test images (%.2f)" % acc)
check(G.class_accuracy(xte[:200], (yte[:200] + 1) % 10, clf) < 0.1, "wrong labels: low accuracy")
f = np.array([[0.0, 0.0], [3.0, 4.0], [0.0, 0.0], [1.0, 0.0], [9.0, 9.0]])
check(abs(G.diversity(f, [0, 0, 1, 1, 2]) - (5.0 + 1.0) / 2) < 1e-9, "mean pair distance per class, then averaged")

# 7.5
flow = gen.load_flow()
xt = torch.randn(4, 1, 28, 28, generator=torch.Generator().manual_seed(3))
y = torch.tensor([1, 1, 1, 1])
with torch.no_grad():
    v = flow(xt, torch.full((4,), 0.6), torch.full((4,), 10, dtype=torch.long))
plain = xt + (0.5 - 0.6) * v
check(torch.allclose(G.classifier_step(flow, clf, xt, 0.6, 0.5, y, 0.0), plain, atol=1e-5),
      "lam = 0 is a plain Euler step of the unconditional model")
xg = G.classifier_step(flow, clf, xt, 0.6, 0.5, y, 0.5)
with torch.no_grad():
    lp = lambda z: torch.log_softmax(clf(z - 0.5 * flow(z, torch.full((4,), 0.5),  # noqa: E731
                                                         torch.full((4,), 10, dtype=torch.long))), 1)[:, 1].mean()
    check(lp(xg) > lp(plain), "guidance raises the classifier's log-probability of the class")

report("test_guidance")
