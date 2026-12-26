"""Tests of dense.py (Lab 10). Run: make test (or python3 test_dense.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import dense as D  # noqa: E402

torch.manual_seed(10)

# 10.1
t = torch.tensor([[0, 0, 1, 255], [1, 1, 2, 2]])
p = torch.tensor([[0, 1, 1, 0], [1, 2, 2, 0]])
want = torch.tensor([[1, 1, 0], [0, 2, 1], [1, 0, 1]])
check(torch.equal(D.confusion(p, t, 3), want), "rows are the truth, columns the prediction; 255 left out")
big_t, big_p = torch.randint(0, 4, (3, 20, 30)), torch.randint(0, 4, (3, 20, 30))
big_t[0, :5] = 255
c = D.confusion(big_p, big_t, 4)
loop = torch.zeros(4, 4, dtype=torch.long)
for tt, pp in zip(big_t.flatten().tolist(), big_p.flatten().tolist()):
    if tt != 255:
        loop[tt, pp] += 1
check(torch.equal(c, loop), "the same counts as a loop over the pixels")
check_eq(int(c.sum()), 3 * 600 - 150, "every labelled pixel once")

# 10.2
m = D.seg_metrics(want)
check(abs(m["acc"] - 4 / 7) < 1e-9, "pixel accuracy 4 of 7")
check(torch.allclose(m["iou"], torch.tensor([1 / 3, 2 / 4, 1 / 3], dtype=torch.float64)), "IoU of each class by hand")
check(torch.allclose(m["dice"], torch.tensor([2 / 4, 4 / 6, 2 / 4], dtype=torch.float64)), "Dice of each class")
check(abs(m["miou"] - (1 / 3 + 1 / 2 + 1 / 3) / 3) < 1e-9, "mIoU is the mean of the classes")
d = D.seg_metrics(torch.tensor([[5, 0, 0], [0, 0, 0], [0, 0, 3]]))
check(math.isnan(d["iou"][1].item()) and abs(d["miou"] - 1.0) < 1e-9,
      "a class never present nor predicted: nan, left out")
check(torch.allclose(m["dice"], 2 * m["iou"] / (1 + m["iou"])), "Dice = 2 IoU / (1 + IoU)")

# 10.3
for stride, k, pad in ((2, 3, 0), (2, 4, 1), (3, 3, 1), (1, 3, 1)):
    x = torch.randn(2, 4, 5, 6)
    w = torch.randn(4, 3, k, k)
    a, b = D.transposed_conv(x, w, stride, pad), F.conv_transpose2d(x, w, stride=stride, padding=pad)
    check(a.shape == b.shape and torch.allclose(a, b, atol=1e-5),
          "as F.conv_transpose2d: stride %d, kernel %d, padding %d" % (stride, k, pad))
ones = D.transposed_conv(torch.ones(1, 1, 4, 4), torch.ones(1, 1, 3, 3), 2, 0)
check(ones[0, 0, 2, 2] == 4 and ones[0, 0, 1, 1] == 1 and ones[0, 0, 1, 2] == 2,
      "kernel 3, stride 2: pixels where 1, 2 or 4 kernels overlap: the checkerboard")

# 10.4
for f in (2, 3, 4):
    w = D.bilinear_kernel(3, f)
    k = 2 * f - f % 2
    check_eq(tuple(w.shape), (3, 3, k, k), "factor %d: kernel %d" % (f, k))
    x = torch.rand(1, 3, 6, 7)
    up = F.conv_transpose2d(x, w, stride=f, padding=f // 2)
    ref = F.interpolate(x, scale_factor=f, mode="bilinear", align_corners=False)
    check(up.shape == ref.shape and torch.allclose(up[..., f:-f, f:-f], ref[..., f:-f, f:-f], atol=1e-6),
          "factor %d: bilinear upsampling away from the border" % f)
check(D.bilinear_kernel(3, 2)[0, 1].abs().max() == 0, "no mixing between channels")

# 10.5
net = D.FCNHead(2).eval()
x = torch.randn(2, 3, 96, 80)
out = net(x)
check_eq(tuple(out.shape), (2, 2, 96, 80), "a score for each class at every input pixel")
f = net.backbone.features(x)[-1]
ref = F.interpolate(net.classify(net.conv(f)), size=(96, 80), mode="bilinear", align_corners=False)
check(torch.allclose(out, ref, atol=1e-6), "last stage, conv, classify, upsample")

# given: the data
ds = D.SegData("val", 64)
x, m = ds[0]
check(x.shape == (3, 64, 64) and m.shape == (64, 64) and set(m.unique().tolist()) <= {0, 1, 255},
      "an item: an image and a mask of 0, 1 and 255")
check_eq(len(ds), 745 - int((D.cv.pets("val").pet_parts == 0).sum()), "the empty trimaps are left out")

report("test_dense")
