"""Tests of cnn.py (Lab 8). Run: make test (or python3 test_cnn.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import cnn as C  # noqa: E402

torch.manual_seed(0)
x = torch.randn(4, 1, 28, 28)
# 8.1
m = C.LeNet()
check_eq(tuple(m.features(x).shape), (4, 16, 5, 5), "the features of LeNet: 16 maps of 5 x 5")
check_eq(m(x).shape, (4, 10), "ten logits")
check_eq(dl.count_params(m), 61706, "61,706 parameters (Lab 7 counted them)")

# 8.2
b = C.BasicBlock(8, 8)
check(isinstance(b.shortcut, nn.Identity), "same shape: the shortcut is the identity")
z = torch.randn(2, 8, 14, 14)
check_eq(tuple(b(z).shape), (2, 8, 14, 14), "the block keeps the shape")
b2 = C.BasicBlock(8, 16, 2)
check_eq(tuple(b2(z).shape), (2, 16, 7, 7), "stride 2 and more channels: half the size, a 1 x 1 shortcut")
check_eq(dl.count_params(b), 2 * 8 * 8 * 9 + 4 * 8, "two 3 x 3 convolutions without bias, two batch norms")
check(bool((b(z) >= 0).all()), "a ReLU after the addition")
b = C.BasicBlock(8, 8)                       # a fresh block: its running statistics are 0 and 1
with torch.no_grad():
    for mod in b.main:
        if isinstance(mod, nn.Conv2d):
            mod.weight.zero_()
b.eval()
check(torch.allclose(b(z), torch.relu(z)), "with the main path at zero, the block passes relu(x) through")

# 8.3
r = C.SmallResNet((16, 32, 64))
check_eq(r(x).shape, (4, 10), "ten logits")
check_eq(len(r.blocks), 3, "one block per width")
check_eq(tuple(r.blocks(r.stem(x)).shape), (4, 64, 7, 7), "28 -> 28 -> 14 -> 7")
check_eq(C.SmallResNet((8, 16), n_classes=5)(x).shape, (4, 5), "other widths and classes")

# 8.4, 8.5
lin = nn.Sequential(nn.Flatten(), nn.Linear(784, 10))
with torch.no_grad():
    lin[1].weight.zero_()
    lin[1].weight[3, 100] = 2.0
    lin[1].weight[3, 200] = -5.0
s = C.saliency(lin, x, torch.full((4,), 3))
check(s.shape == (4, 28, 28) and abs(float(s[0].flatten()[200]) - 5) < 1e-6 and abs(float(s[0].flatten()[100]) - 2) < 1e-6,
      "for a linear model, saliency is |the weight of the pixel|")
check(not lin.training, "saliency sets evaluation mode")
cam = C.grad_cam(r, r.blocks[-1], x, torch.tensor([0, 1, 2, 3]))
check(cam.shape == (4, 28, 28) and float(cam.min()) >= 0 and float(cam.max()) <= 1 + 1e-6, "four maps in [0, 1]")
check(not cam.requires_grad and len(r.blocks[-1]._forward_hooks) == 0, "no gradient kept, the hook removed")
report("test_cnn")
