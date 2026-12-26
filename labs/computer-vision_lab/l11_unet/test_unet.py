"""Tests of unet.py (Lab 11). Run: make test (or python3 test_unet.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch import nn  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import unet as U  # noqa: E402

torch.manual_seed(11)

# 11.1
blk = U.DecoderBlock(16, 8, 12).eval()
x, skip = torch.randn(2, 16, 5, 6), torch.randn(2, 8, 10, 12)
y = blk(x, skip)
check_eq(tuple(y.shape), (2, 12, 10, 12), "the skip's size, cout channels")
ref = blk.conv(torch.cat([F.interpolate(x, size=(10, 12), mode="bilinear", align_corners=False), skip], 1))
check(torch.allclose(y, ref, atol=1e-6), "upsample, join (x first), convolve")
y2 = blk(x, torch.randn(2, 8, 11, 13))
check_eq(tuple(y2.shape), (2, 12, 11, 13), "an odd-sized skip: upsample to its exact size")

# 11.2
net = U.UNetS(3).eval()
x = torch.randn(2, 3, 96, 112)
out = net(x)
check_eq(tuple(out.shape), (2, 3, 96, 112), "scores at every input pixel")
f2, f4, f8, f16 = net.backbone.features(x)
ref = F.interpolate(net.classify(net.dec2(net.dec4(net.dec8(f16, f8), f4), f2)), size=(96, 112), mode="bilinear",
                    align_corners=False)
check(torch.allclose(out, ref, atol=1e-5), "encoder, three decoder blocks, classify, upsample")
x2 = x.clone()
x2[:, :, 40:42, 50:52] += 5
check((net(x2) - out).abs().amax(1)[0, 40:42, 50:52].min() > 0, "a small change shows at its own pixels")

# 11.3
logits = torch.randn(2, 2, 6, 6)
mask = torch.randint(0, 2, (2, 6, 6))
mask[0, 0] = 255
p = F.softmax(logits, 1)
keep = (mask != 255).float()
ds = []
for c in range(2):
    pc, yc = p[:, c] * keep, (mask == c).float() * keep
    ds.append((2 * (pc * yc).sum() + 1) / (pc.sum() + yc.sum() + 1))
check(torch.allclose(U.dice_loss(logits, mask), 1 - (ds[0] + ds[1]) / 2, atol=1e-6), "the formula, ignored pixels out")
perfect = torch.where(F.one_hot(mask.clamp(max=1), 2).permute(0, 3, 1, 2).bool(), 20.0, -20.0)
check(U.dice_loss(perfect, mask) < 0.01, "a perfect prediction: near 0")
lg = logits.clone().requires_grad_(True)
U.dice_loss(lg, mask).backward()
check(lg.grad.abs().sum() > 0 and lg.grad[0, :, 0].abs().max() == 0, "gradients, but none at the ignored pixels")

# 11.4
m = torch.zeros(20, 20, dtype=torch.long)
m[5:15, 5:15] = 1
b = U.border_band(m, 2)
check(b[10, 10] == 0 and b[0, 0] == 0, "far inside and far outside are not in the band")
check(b[10, 4] and b[10, 5] and b[10, 6] and not b[10, 2] and not b[10, 7], "the band reaches 2 pixels each way")
check_eq(int(b.sum()), 14 * 14 - 6 * 6, "a 10 x 10 square, width 2: 196 - 36 pixels")
m2 = m.clone()
m2[5, 5:15] = 255
check(not U.border_band(m2, 2)[5, 8], "ignored pixels are not in the band")
check_eq(tuple(U.border_band(torch.stack([m, m]), 1).shape), (2, 20, 20), "works on a batch")

# 11.5
check_eq(U.receptive_field([(3, 1, 1)] * 2), (5, 1), "two 3 x 3 convolutions: 5")
check_eq(U.receptive_field([(3, 2, 1), (3, 2, 1)]), (7, 4), "stride 2 then 3 x 3: 3 + 2 x 2")
check_eq(U.receptive_field([(3, 1, 2)]), (5, 1), "dilation 2 spreads a 3 x 3 over 5")
layers = [(3, 2, 1), (3, 1, 2), (3, 1, 4)]
r, j = U.receptive_field(layers)
seq = nn.Sequential(*[nn.Conv2d(1, 1, k, s, d * (k // 2), dilation=d, bias=False) for k, s, d in layers])
for c in seq:
    nn.init.constant_(c.weight, 1.0)
x = torch.zeros(1, 1, 64, 64, requires_grad=True)
o = seq(x)
o[0, 0, o.shape[2] // 2, o.shape[3] // 2].backward()
rows = (x.grad[0, 0].abs().sum(1) > 0).nonzero()
check_eq(int(rows.max() - rows.min() + 1), r, "the formula agrees with the gradient of one output pixel")

report("test_unet")
