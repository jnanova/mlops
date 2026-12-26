"""Tests of instances.py (Lab 12). Run: make test (or python3 test_instances.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torchvision.ops as ops  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import instances as I  # noqa: E402

torch.manual_seed(12)

# 12.1
inst = torch.zeros(40, 50, dtype=torch.uint8)
inst[10:20, 10:30] = 1
inst[25:35, 5:45] = 2
inst[24, 5:45] = 255
t, k = I.mask_targets(inst, torch.tensor([1, 2]), torch.tensor([[10.0, 10, 30, 20], [5.0, 24, 45, 35]]), 14)
check_eq((tuple(t.shape), tuple(k.shape)), ((2, 14, 14), (2, 14, 14)), "one target and one 'known' map per box")
check(torch.allclose(t[0][1:-1, 1:-1], torch.ones(12, 12)) and t[0].min() > 0.7 and
      torch.allclose(k[0], torch.ones(14, 14)),
      "a box that is exactly the object: 1 inside (the edge samples blend with the outside), all known")
check(t[1][0].max() < 0.5 and t[1][2:-1].min() > 0.99 and k[1][0].max() < 0.5,
      "the unlabelled row: target low, unknown")
t2, _ = I.mask_targets(inst, torch.tensor([1]), torch.tensor([[0.0, 0, 40, 30]]), 14)
check(abs(t2.mean().item() - 200 / 1200) < 0.03, "a box larger than the object: the target's mean is the share")

# 12.2
head = I.MaskHead().eval()
feat = torch.randn(2, 64, 16, 16)
boxes = [torch.tensor([[4.0, 4, 40, 30]]), torch.tensor([[0.0, 0, 64, 64], [10.0, 20, 30, 50]])]
out = head(feat, boxes)
check_eq(tuple(out.shape), (3, 28, 28), "one 28 x 28 score map per box")
r = ops.roi_align(feat, boxes, 14, 0.25, 2, aligned=True)
check(torch.allclose(out, head.out(head.up(head.convs(r)))[:, 0], atol=1e-5), "RoI Align at stride 4, then the layers")
feat2 = feat.clone()
feat2[0] = 0
check(torch.allclose(head(feat2, boxes)[1:], out[1:], atol=1e-6), "the boxes of image 1 read image 1's features")

# 12.3
big = torch.full((1, 28, 28), 20.0)
p = I.paste_masks(big, torch.tensor([[2.0, 3.0, 7.5, 9.0]]), 12, 12)[0]
want = torch.zeros(12, 12)
want[3:9, 2:7] = 1                                # centres 2.5..6.5 in x, 3.5..8.5 in y
check(torch.allclose(p, want, atol=1e-6), "1 at exactly the pixels whose centre is in the box")
half = torch.full((1, 28, 28), -20.0)
half[:, :, :14] = 20.0
p = I.paste_masks(half, torch.tensor([[0.0, 0, 40, 20]]), 20, 40)[0]
check(p[:, :19].min() > 0.99 and p[:, 21:].max() < 0.01, "the left half of the mask lands on the left half of the box")
t, _ = I.mask_targets(inst, torch.tensor([2]), torch.tensor([[3.0, 22, 47, 37]]), 28)
back = I.paste_masks(torch.logit(t.clamp(1e-4, 1 - 1e-4)), torch.tensor([[3.0, 22, 47, 37]]), 40, 50)[0] > 0.5
check(I.mask_iou(back[None], (inst == 2)[None])[0, 0] > 0.9, "a target pasted back is the object again")

# 12.4
a = torch.rand(3, 10, 12) > 0.5
b = torch.rand(4, 10, 12) > 0.5
iou = I.mask_iou(a, b)
loop = torch.tensor([[float((x & y).sum()) / float((x | y).sum()) for y in b] for x in a])
check(torch.allclose(iou, loop), "the IoU of every pair, as a loop")
valid = torch.ones(10, 12, dtype=torch.bool)
valid[:, :6] = False
loop = torch.tensor([[float((x & y & valid).sum()) / float(((x | y) & valid).sum()) for y in b] for x in a])
check(torch.allclose(I.mask_iou(a, b, valid), loop), "only the valid pixels count")
check(I.mask_iou(torch.zeros(1, 4, 4, dtype=torch.bool), torch.zeros(1, 4, 4, dtype=torch.bool))[0, 0] == 0,
      "two empty masks: 0, not a division by zero")

# 12.5
gt = torch.zeros(20, 20, dtype=torch.long)
gt[2:8, 2:8], gt[10:18, 10:18] = 1, 2
gt[0, :] = 255
iou_sum, tp, fp, fn = I.pq_counts(gt.clone().masked_fill(gt == 255, 0), {1: 0, 2: 1}, gt, {1: 0, 2: 1}, 2)
check(torch.equal(tp, torch.tensor([1.0, 1.0])) and torch.equal(fp + fn, torch.zeros(2)) and
      torch.allclose(iou_sum, torch.ones(2)), "a perfect prediction: one true positive of IoU 1 in each class")
pred = torch.zeros(20, 20, dtype=torch.long)
pred[2:8, 3:9] = 5                    # IoU 30/42 with segment 1
pred[10:12, 10:12] = 6                # far too small for segment 2
iou_sum, tp, fp, fn = I.pq_counts(pred, {5: 0, 6: 1}, gt, {1: 0, 2: 1}, 2)
check(torch.equal(tp, torch.tensor([1.0, 0.0])) and torch.equal(fp, torch.tensor([0.0, 1.0])) and
      torch.equal(fn, torch.tensor([0.0, 1.0])) and abs(iou_sum[0].item() - 30 / 42) < 1e-6,
      "an overlap of 30/42 matches; a segment of IoU 4/64 is a false positive and leaves a false negative")
_, tp, fp, fn = I.pq_counts(pred, {5: 1, 6: 1}, gt, {1: 0, 2: 1}, 2)
check(tp.sum() == 0 and fp[1] == 2 and fn.sum() == 2, "the right pixels with the wrong class do not match")
r = I.pq([I.pq_counts(gt.clone().masked_fill(gt == 255, 0), {1: 0, 2: 1}, gt, {1: 0, 2: 1}, 2),
          I.pq_counts(pred, {5: 0, 6: 1}, gt, {1: 0, 2: 1}, 2)])
want_cat = ((1 + 30 / 42) / 2) * (2 / 2)
want_dog = 1.0 * (1 / (1 + 0.5 + 0.5))
check(abs(r["pq"] - (want_cat + want_dog) / 2) < 1e-6, "PQ over two images, by hand")

report("test_instances")
