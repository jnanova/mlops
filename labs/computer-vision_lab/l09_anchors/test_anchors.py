"""Tests of anchors.py (Lab 9). Run: make test (or python3 test_anchors.py)."""
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torchvision.ops as ops  # noqa: E402
from torchvision.models.detection._utils import BoxCoder, Matcher  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import anchors as A  # noqa: E402

torch.manual_seed(9)

# 9.1
a = A.make_anchors(2, 3, 16, (32,), (0.5, 1.0, 2.0))
check_eq(tuple(a.shape), (2 * 3 * 3, 4), "h w sizes ratios anchors")
check(torch.allclose(a[4], torch.tensor([8.0, -8.0, 40.0, 24.0])),
      "cell (0, 1), ratio 1: a 32 x 32 box centred at (24, 8)")
w, h = 32 / math.sqrt(2), 32 * math.sqrt(2)
check(torch.allclose(a[5], torch.tensor([24 - w / 2, 8 - h / 2, 24 + w / 2, 8 + h / 2])), "ratio 2: twice as tall")
areas = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])
check(torch.allclose(areas, torch.full_like(areas, 32.0 ** 2)), "every shape keeps the area s^2")
a2 = A.make_anchors(1, 1, 8, (16, 32), (1.0, 2.0))
check(torch.allclose(a2[1, 2] - a2[1, 0], torch.tensor(16 / math.sqrt(2))) and
      torch.allclose(a2[2, 2] - a2[2, 0], torch.tensor(32.0)), "sizes outer, ratios inner")

# 9.2
anc = A.make_anchors(8, 8, 16, (24, 48, 96), (0.5, 1.0, 2.0))
for trial in range(5):
    xy = torch.rand(4, 2) * 90
    gt = torch.cat([xy, xy + torch.rand(4, 2) * 60 + 12], 1)
    labels, matched = A.label_anchors(anc, gt, 0.5, 0.4)
    tv = Matcher(0.5, 0.4, allow_low_quality_matches=True)(ops.box_iou(gt, anc))
    ok = torch.equal(labels == 1, tv >= 0) and torch.equal(labels == -1, tv == -2) and \
        torch.equal(labels == 0, tv == -1) and torch.equal(matched[labels == 1], tv[tv >= 0])
    if not ok:
        break
check(ok, "the same labels and matches as torchvision's Matcher (allow_low_quality_matches)")
tiny = torch.tensor([[60.0, 60.0, 66.0, 66.0]])
labels, matched = A.label_anchors(anc, tiny, 0.5, 0.4)
check(labels.eq(1).sum() >= 1 and (ops.box_iou(anc, tiny)[:, 0][labels == 1] < 0.5).all(),
      "a box too small for any anchor still gets its best anchor")

# 9.3, 9.4
coder = BoxCoder(weights=(1.0, 1.0, 1.0, 1.0))
anc2 = anc[torch.randperm(len(anc))[:50]]
gt2 = anc2 + torch.randn(50, 4) * 6
gt2 = torch.cat([torch.minimum(gt2[:, :2], gt2[:, 2:] - 2), torch.maximum(gt2[:, :2] + 2, gt2[:, 2:])], 1)
d = A.encode(anc2, gt2)
check(torch.allclose(d, coder.encode_single(gt2, anc2), atol=1e-5), "deltas as torchvision's BoxCoder")
check(torch.allclose(A.decode(anc2, d), gt2, atol=1e-4), "decode(encode) gives the boxes back")
check(torch.allclose(A.decode(anc2, d), coder.decode_single(d, anc2), atol=1e-4), "decode as BoxCoder")
check(torch.allclose(A.encode(anc2, anc2), torch.zeros(50, 4), atol=1e-6), "a box on its own anchor: all zeros")

# 9.5
feat = torch.randn(5, 12, 15, dtype=torch.float64)
rois = torch.tensor([[10.0, 12, 90, 70], [0.0, 0, 240, 192], [100.0, 50, 108, 58], [-20.0, -10, 30, 25],
                     [200.0, 150, 260, 210]], dtype=torch.float64)
for out, scale, s in ((7, 1 / 16, 2), (3, 1 / 16, 1), (5, 0.125, 3)):
    mine = A.roi_align(feat, rois, out, scale, s)
    tv = ops.roi_align(feat[None], [rois], out, scale, s, aligned=True)
    check(mine.shape == tv.shape and torch.allclose(mine, tv, atol=1e-9),
          "as torchvision.ops.roi_align: out %d, scale %.4f, sampling %d" % (out, scale, s))
flat = torch.ones(1, 10, 10)
check(torch.allclose(A.roi_align(flat, torch.tensor([[16.0, 16, 64, 64]]), 4, 1 / 8, 2), torch.ones(1, 1, 4, 4)),
      "a flat map stays flat inside the image")

# 9.6
prob = torch.softmax(torch.randn(5, 3), 1)
pb = torch.tensor([[0.0, 0, 20, 20], [30.0, 30, 60, 70], [5.0, 5, 25, 25], [70.0, 0, 90, 30], [40.0, 40, 50, 50]])
gl = torch.tensor([1, 2])
gb = torch.tensor([[2.0, 1, 22, 21], [32.0, 28, 60, 72]])
cost = A.detr_cost(prob, pb, gl, gb, 100)
check_eq(tuple(cost.shape), (5, 2), "one row per query, one column per true box")
c00 = -prob[0, 1] + 5 * ((torch.tensor([10.0, 10, 20, 20]) - torch.tensor([12.0, 11, 20, 20])).abs().sum() / 100) \
    - 2 * ops.generalized_box_iou(pb[:1], gb[:1])[0, 0]
check(torch.allclose(cost[0, 0], c00, atol=1e-6), "query 0 against box 0, by hand")
q, m = A.assign(cost)
best = min(sum(cost[p[k], k] for k in range(2)) for p in itertools.permutations(range(5), 2))
check(abs(sum(cost[q[k], m[k]] for k in range(2)) - best) < 1e-5, "the least total cost of all 20 ways")
check(set(q.tolist()) <= {0, 1, 2} and q[m.argsort()][1] == 1, "the queries that sit on the boxes win them")

report("test_anchors")
