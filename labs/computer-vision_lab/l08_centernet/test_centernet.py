"""Tests of centernet.py (Lab 8). Run: make test (or python3 test_centernet.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import centernet as Cn  # noqa: E402

torch.manual_seed(8)

# 8.1
heat = torch.zeros(20, 30)
Cn.draw_gaussian(heat, 10, 8, 2.0, 1.0)
check(heat[8, 10] == 1.0 and heat.max() == 1.0, "the peak is exactly 1 at (column 10, row 8)")
check(abs(heat[8, 12].item() - math.exp(-0.5)) < 1e-6 and abs(heat[9, 10].item() - math.exp(-0.5)) < 1e-6,
      "one sx along x and one sy along y: exp(-1/2)")
check(torch.allclose(heat[:, 10 - 5:10].flip(1), heat[:, 11:16]), "symmetric left and right")
check(heat[8, 17] == 0 and heat[4, 10] == 0, "nothing beyond 3 sx and 3 sy")
Cn.draw_gaussian(heat, 13, 8, 2.0, 1.0)
check(heat[8, 10] == 1.0 and heat[8, 13] == 1.0, "a second bump keeps the first peak (the larger value wins)")
edge = torch.zeros(5, 5)
Cn.draw_gaussian(edge, 0, 4, 3.0, 3.0)
check(edge[4, 0] == 1.0 and edge[0, 4] > 0, "a bump at the corner is cut to the grid")

# 8.2
tg = Cn.make_targets(torch.tensor([[8.0, 8, 24, 40]]), torch.tensor([1]), 2, 64, 4)
check_eq({k: tuple(v.shape) for k, v in tg.items()}, dict(heat=(2, 16, 16), wh=(2, 16, 16), off=(2, 16, 16),
                                                          mask=(16, 16)), "the shapes of the targets")
check(tg["heat"][1, 6, 4] == 1.0 and tg["heat"][0].max() == 0, "the peak in the map of class 1, at row 6, column 4")
check(torch.equal(tg["wh"][:, 6, 4], torch.tensor([4.0, 8.0])) and tg["mask"].sum() == 1, "size in cells, one centre")
check(torch.equal(tg["off"][:, 6, 4], torch.tensor([0.0, 0.0])), "a centre on a cell corner: no offset")
tg = Cn.make_targets(torch.tensor([[10.0, 10, 21, 23]]), torch.tensor([0]), 2, 64, 4)
check(torch.allclose(tg["off"][:, 4, 3], torch.tensor([0.875, 0.125])), "the offset is the part the cell loses")
check(abs(tg["heat"][0, 4, 4].item() - math.exp(-2.0)) < 1e-6, "a small box: the spread is at least half a cell")
tg = Cn.make_targets(torch.tensor([[8.0, 8, 72, 40]]), torch.tensor([0]), 1, 96, 4)
sx, sy = Cn.ALPHA * 16 / 6, Cn.ALPHA * 8 / 6
check(abs(tg["heat"][0, 6, 11].item() - math.exp(-0.5 / sx ** 2)) < 1e-6 and
      abs(tg["heat"][0, 7, 10].item() - math.exp(-0.5 / sy ** 2)) < 1e-6,
      "sx = ALPHA w / 6 and sy = ALPHA h / 6, in cells")

# 8.3
logits = torch.randn(2, 3, 8, 8)
heat = torch.rand(2, 3, 8, 8) * 0.9
heat[0, 1, 3, 3] = heat[1, 2, 5, 1] = heat[1, 0, 0, 0] = 1.0
p = torch.sigmoid(logits)
pos = heat == 1
want = (-(1 - p[pos]) ** 2 * torch.log(p[pos])).sum() + (-(1 - heat[~pos]) ** 4 * p[~pos] ** 2 *
                                                         torch.log(1 - p[~pos])).sum()
check(torch.allclose(Cn.focal_loss(logits, heat), want / 3, atol=1e-5), "the formula, divided by the 3 centres")
big = torch.where(pos, torch.tensor(30.0), torch.tensor(-30.0))
check(Cn.focal_loss(big, heat) < 1e-6, "a perfect prediction costs nothing")
near, far = torch.zeros(1, 1, 1, 2), torch.zeros(1, 1, 1, 2)
near[0, 0, 0, 1], far[0, 0, 0, 1] = 0.9, 0.0
check(Cn.focal_loss(torch.full((1, 1, 1, 2), 2.0), near) < Cn.focal_loss(torch.full((1, 1, 1, 2), 2.0), far),
      "a high score next to a centre is punished less than far from it")
check(torch.isfinite(Cn.focal_loss(torch.full((1, 1, 2, 2), 200.0), torch.zeros(1, 1, 2, 2))),
      "no log of 0 for very confident scores")

# 8.4
neck = Cn.UpNeck(16).eval()
f4, f8, f16 = torch.randn(2, 64, 20, 24), torch.randn(2, 128, 10, 12), torch.randn(2, 256, 5, 6)
y = neck(f4, f8, f16)
check_eq(tuple(y.shape), (2, 16, 20, 24), "one map of width channels at stride 4")
up = lambda t: F.interpolate(t, scale_factor=2, mode="bilinear", align_corners=False)  # noqa: E731
x = neck.smooth8(up(neck.lat16(f16)) + neck.lat8(f8))
check(torch.allclose(y, neck.smooth4(up(x) + neck.lat4(f4)), atol=1e-6), "top-down: upsample and add, twice")
net = Cn.CenterNet(2).eval()
out = net(torch.randn(1, 3, 64, 64))
check_eq({k: tuple(v.shape) for k, v in out.items()}, dict(heat=(1, 2, 16, 16), wh=(1, 2, 16, 16), off=(1, 2, 16, 16)),
         "the heads of the whole detector at stride 4")

# 8.5
out = dict(heat=torch.full((1, 2, 16, 16), -10.0), wh=torch.zeros(1, 2, 16, 16), off=torch.zeros(1, 2, 16, 16))
out["heat"][0, 1, 5, 7] = 5.0
out["heat"][0, 1, 5, 8] = 4.0                  # a neighbour, lower: not a peak
out["heat"][0, 0, 12, 2] = -1.0                # a weak peak elsewhere
out["wh"][0, :, 5, 7] = torch.tensor([3.0, 2.0])
out["off"][0, :, 5, 7] = torch.tensor([0.25, 0.5])
d = Cn.decode(out, 4, 10, 0.3)[0]
check_eq(len(d["boxes"]), 1, "the neighbour is not a peak; the weak peak is below the threshold")
check(torch.allclose(d["boxes"][0], torch.tensor([23.0, 18.0, 35.0, 26.0])) and d["labels"][0] == 1,
      "centre ((7 + 0.25) 4, (5 + 0.5) 4), size (3 4, 2 4), class 1")
check(abs(d["scores"][0].item() - torch.sigmoid(torch.tensor(5.0)).item()) < 1e-6, "the score is the sigmoid")
check_eq(len(Cn.decode(out, 4, 10, 0.2)[0]["boxes"]), 2, "a lower threshold keeps the weak peak (0.27)")
boxes = torch.tensor([[10.0, 12, 40, 50], [70.0, 20, 120, 60], [30.0, 80, 60, 118]])
labels = torch.tensor([0, 1, 1])
tg = Cn.make_targets(boxes, labels, 2, 128, 4)
fake = dict(heat=torch.logit(tg["heat"].clamp(1e-4, 1 - 1e-4))[None], wh=tg["wh"][None], off=tg["off"][None])
d = Cn.decode(fake, 4, 10, 0.9)[0]
check(len(d["boxes"]) == 3 and torch.allclose(d["boxes"][d["boxes"][:, 0].argsort()], boxes[boxes[:, 0].argsort()],
                                              atol=1e-3), "targets decoded give back the boxes")

report("test_centernet")
