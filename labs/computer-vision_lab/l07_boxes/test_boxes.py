"""Tests of boxes.py (Lab 7). Run: make test (or python3 test_boxes.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torchvision.ops as ops  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import boxes as B  # noqa: E402

torch.manual_seed(7)


def rand_boxes(n, size=100.0):
    xy = torch.rand(n, 2) * size
    return torch.cat([xy, xy + torch.rand(n, 2) * size / 2 + 1], 1)


a, b = rand_boxes(30), rand_boxes(20)

# 7.1
for src in ("xyxy", "xywh", "cxcywh"):
    for dst in ("xyxy", "xywh", "cxcywh"):
        x = ops.box_convert(a, "xyxy", src)
        check(torch.allclose(B.convert(x, src, dst), ops.box_convert(x, src, dst), atol=1e-4),
              "%s to %s as torchvision.ops.box_convert" % (src, dst))
check(torch.allclose(B.convert(torch.tensor([[10.0, 20, 4, 6]]), "cxcywh", "xyxy"), torch.tensor([[8.0, 17, 12, 23]])),
      "a centre box by hand")

# 7.2
check(torch.allclose(B.box_iou(a, b), ops.box_iou(a, b), atol=1e-6), "IoU of all pairs as torchvision.ops.box_iou")
check(abs(B.box_iou(torch.tensor([[0.0, 0, 2, 2]]), torch.tensor([[1.0, 0, 3, 2]])).item() - 1 / 3) < 1e-6,
      "half-overlapping squares: 2 / 6")
check(B.box_iou(torch.tensor([[0.0, 0, 1, 1]]), torch.tensor([[2.0, 2, 3, 3]])).item() == 0, "boxes apart: 0")
check_eq(tuple(B.box_iou(a, b).shape), (30, 20), "the shape (N, M)")

# 7.3
check(torch.allclose(B.giou(a, b), ops.generalized_box_iou(a, b), atol=1e-6), "as torchvision.ops.generalized_box_iou")
far = B.giou(torch.tensor([[0.0, 0, 1, 1]]), torch.tensor([[2.0, 0, 3, 1], [9.0, 0, 10, 1]]))
check(far[0, 0] > far[0, 1] and far[0, 1] < 0, "GIoU still ranks boxes that do not meet: nearer is higher")
check(abs(far[0, 0].item() - (0 - (3 - 2) / 3)) < 1e-6, "a case by hand: IoU 0, union 2, enclosing box 3")

# 7.4
for thr in (0.3, 0.5, 0.7):
    bx = rand_boxes(200, 60)
    sc = torch.rand(200)
    check(torch.equal(B.nms(bx, sc, thr), ops.nms(bx, sc, thr)), "NMS at %.1f as torchvision.ops.nms" % thr)
bx = torch.tensor([[0.0, 0, 10, 10], [1.0, 1, 11, 11], [20.0, 20, 30, 30]])
check_eq(B.nms(bx, torch.tensor([0.9, 0.8, 0.7]), 0.5).tolist(), [0, 2], "the weaker of two close boxes goes")
check_eq(B.nms(bx, torch.tensor([0.8, 0.9, 0.7]), 0.5).tolist(), [1, 2], "the order is by score")

# 7.5
bx = rand_boxes(300, 60)
sc = torch.rand(300)
cl = torch.randint(0, 3, (300,))
check(torch.equal(B.classwise_nms(bx, sc, cl, 0.5), ops.batched_nms(bx, sc, cl, 0.5)),
      "class by class as torchvision.ops.batched_nms")
check_eq(B.classwise_nms(bx[:2] * 0 + torch.tensor([0.0, 0, 10, 10]), sc[:2], torch.tensor([0, 1]), 0.5).numel(), 2,
         "the same box in two classes: both kept")

# 7.6
gt = torch.tensor([[0.0, 0, 10, 10], [20.0, 0, 30, 10]])
det = torch.tensor([[0.0, 0, 10, 10], [1.0, 0, 11, 10], [20.0, 0, 29, 10], [50.0, 50, 60, 60]])
check_eq(B.match(det, torch.tensor([0.9, 0.95, 0.5, 0.99]), gt, 0.5).tolist(), [False, True, True, False],
         "the best-scored of two copies takes the box; the copy is a false positive")
check_eq(B.match(det[:1], torch.tensor([1.0]), torch.zeros(0, 4), 0.5).tolist(), [False], "no true box: false")
check_eq(B.match(torch.tensor([[0.0, 0, 10, 10]]), torch.tensor([1.0]), torch.tensor([[0.0, 0, 10, 15]]), 0.7).tolist(),
         [False], "IoU 0.67 is below a threshold of 0.7")

# 7.7
tp = torch.tensor([True, False, True, False])
sc = torch.tensor([0.9, 0.8, 0.7, 0.6])
check(abs(B.average_precision(tp, sc, 2, "all") - (0.5 * 1 + 0.5 * 2 / 3)) < 1e-9, "all points, by hand: 0.833")
want101 = (51 * 1 + 50 * 2 / 3) / 101
check(abs(B.average_precision(tp, sc, 2, "101") - want101) < 1e-9, "101 points, by hand")
check(abs(B.average_precision(tp, sc, 4, "all") - (0.25 * 1 + 0.25 * 2 / 3)) < 1e-9, "recall that never reaches 1")
check(abs(B.average_precision(tp, sc, 4, "101") - (26 * 1 + 25 * 2 / 3) / 101) < 1e-9,
      "101 points: 0 beyond the largest recall")
check(abs(B.average_precision(tp.flip(0), sc, 2, "all") - (0.5 * 0.5 + 0.5 * 0.5)) < 1e-9,
      "the envelope: precision 1/3 after the third detection is raised to the 2/4 that comes later")
check(math.isnan(B.average_precision(tp, sc, 0)), "no true box: nan")
check(B.average_precision(torch.zeros(0, dtype=torch.bool), torch.zeros(0), 3) == 0.0, "no detection: 0")
check(abs(B.average_precision(torch.tensor([True, True]), torch.tensor([0.5, 0.5]), 2, "all") - 1.0) < 1e-9,
      "ties keep their order (a stable sort)")

# 7.8
p = rand_boxes(16)
t = rand_boxes(16)
check(torch.allclose(B.giou_loss(p, t), ops.generalized_box_iou_loss(p, t, reduction="mean"), atol=1e-6),
      "as torchvision.ops.generalized_box_iou_loss")
check(B.giou_loss(t, t).abs() < 1e-6, "a perfect box: 0")
pp = p.clone().requires_grad_(True)
B.giou_loss(pp + 1000, t).backward()
check(pp.grad.abs().sum() > 0, "a gradient even when the boxes are far apart")

report("test_boxes")
