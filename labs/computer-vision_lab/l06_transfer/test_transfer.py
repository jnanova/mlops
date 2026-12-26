"""Tests of transfer.py (Lab 6). Run: make test (or python3 test_transfer.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch import nn  # noqa: E402

import cv  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import transfer as T  # noqa: E402

torch.manual_seed(6)
dev = torch.device("cpu")

# 6.1
net = cv.ResNetS(5)
net.train()
batches = [(torch.randn(4, 3, 32, 32), torch.tensor([0, 1, 2, 3])), (torch.randn(3, 3, 32, 32), torch.tensor([4, 0, 1]))]
before = net.stem[1].running_mean.clone()
X, y = T.extract(net, batches, dev)
check_eq(tuple(X.shape), (7, 256), "one row of 256 numbers per image")
check_eq(y.tolist(), [0, 1, 2, 3, 4, 0, 1], "the labels, in order")
check(torch.equal(net.stem[1].running_mean, before) and not net.training,
      "eval mode: batch norm's running numbers are not changed")
check(not X.requires_grad, "no gradients are kept")
check(torch.allclose(X[:4], net.embed(batches[0][0]), atol=1e-5), "the same numbers as model.embed")

# 6.2
centres = torch.randn(3, 10) * 4 + 7
yy = torch.arange(300) % 3
XX = centres[yy] + torch.randn(300, 10)
layer, mean, std = T.linear_probe(XX, yy, 3, steps=200)
check(isinstance(layer, nn.Linear) and layer.out_features == 3, "a linear layer with one output per class")
check(torch.allclose(mean, XX.mean(0)) and torch.allclose(std, XX.std(0), atol=1e-4), "standardised by X itself")
check(((layer((XX - mean) / std).argmax(1)) == yy).float().mean() == 1.0, "separable clusters are learnt exactly")
l2, _, _ = T.linear_probe(XX, yy, 3, steps=200)
check(torch.equal(layer.weight, l2.weight), "the seed makes it repeatable")

# 6.3
net = cv.ResNetS(37)
groups = T.body_and_head(net, 0.1)
check_eq([m for _, m in groups], [1.0, 0.1], "the head at the full rate, the body at a tenth")
check_eq(len(groups[0][0]), 2, "the head: its weight and its bias")
check_eq(len(groups[0][0]) + len(groups[1][0]), len(list(net.parameters())), "every parameter in exactly one group")
check(all(p is not net.head.weight for p in groups[1][0]), "the head is not in the body")

# 6.4
probs = torch.tensor([[0.8, 0.2]] * 10)
labels = torch.tensor([0] * 8 + [1] * 2)
check(abs(T.ece(probs, labels)) < 1e-6, "80% confident and 80% right: ECE 0")
probs = torch.tensor([[1.0, 0.0]] * 4)
check(abs(T.ece(probs, torch.tensor([0, 1, 0, 1])) - 0.5) < 1e-6, "certain but right half the time: ECE 0.5")
probs = torch.tensor([[0.9, 0.1], [0.6, 0.4], [0.55, 0.45], [0.95, 0.05]])
want = 0.5 * abs(1 - 0.925) + 0.25 * abs(1 - 0.6) + 0.25 * abs(0 - 0.55)      # bins 9 (0.9, 0.95), 6 and 5
check(abs(T.ece(probs, torch.tensor([0, 0, 1, 0]), bins=10) - want) < 1e-6, "a small case worked by hand")

# 6.5
z = torch.randn(6000, 5) * 1.5
lab = torch.multinomial(F.softmax(z, 1), 1).squeeze(1)       # labels drawn from the model itself: calibrated
t3 = T.fit_temperature(3 * z, lab)
check(2.6 < t3 < 3.4, "scores made 3 times too confident give T near 3 (got %.2f)" % t3)
check(0.85 < T.fit_temperature(z, lab) < 1.15, "calibrated scores give T near 1")

# 6.6
x = torch.rand(4, 3, 40, 40)
g = torch.Generator().manual_seed(1)
damage = {}
for kind in ("noise", "blur", "contrast", "jpeg"):
    outs = [T.corrupt(x, kind, s, g) for s in (1, 2, 3)]
    check(all(o.shape == x.shape and o.dtype == torch.float32 and o.min() >= 0 and o.max() <= 1 for o in outs),
          "%s: images of the same shape in [0, 1]" % kind)
    d = [((o - x) ** 2).mean().item() for o in outs]
    check(d[0] < d[1] < d[2], "%s: more severe, more damage" % kind)
c = T.corrupt(x, "contrast", 3)
check(torch.allclose(c.std(dim=(1, 2, 3)), 0.2 * x.std(dim=(1, 2, 3)), atol=1e-5), "contrast 0.2: a fifth of the spread")
n = T.corrupt(torch.full((1, 3, 64, 64), 0.5), "noise", 2, torch.Generator().manual_seed(2))
check(abs(n.std().item() - 0.08) < 0.005, "noise of standard deviation 0.08")
check(T.corrupt(x, "blur", 2).std() < x.std(), "blur smooths")


# 6.7
class TopLeft(nn.Module):
    def __init__(self):
        super().__init__()
        self.w = nn.Parameter(torch.ones(1))

    def forward(self, x):
        s = x[:, :, :8, :8].mean(dim=(1, 2, 3)) * 10 * self.w
        return torch.stack([s, torch.zeros_like(s)], 1)


x = torch.ones(3, 32, 32)
m = T.occlusion_map(TopLeft(), x, 0, patch=8, stride=8)
check_eq(tuple(m.shape), (4, 4), "a 4 x 4 grid of positions")
check(m[0, 0] > 0.4 and m.flatten()[1:].abs().max() < 1e-6, "only the corner the model looks at matters")
m2 = T.occlusion_map(TopLeft(), x, 0, patch=8, stride=4, batch=5)
check_eq(tuple(m2.shape), (7, 7), "stride 4: 7 x 7 positions, in batches of 5")
check(m2[0, 1] > 0 and m2[0, 2] == 0, "a patch half over the corner matters, one beside it does not")

report("test_transfer")
