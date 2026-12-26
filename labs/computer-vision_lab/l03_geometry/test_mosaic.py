"""Tests of mosaic.py (Lab 3). Run: make test (or python3 test_mosaic.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

import cv  # noqa: E402
from labtest import check, report  # noqa: E402
import mosaic as Mo  # noqa: E402

# 3.9
img = torch.rand(3, 40, 60)
mask = torch.zeros(40, 60, dtype=torch.long)
mask[10:30, 20:40] = 1
mask[10, 20:40] = cv.IGNORE
canvas = torch.zeros(3, 50, 50)
inst = torch.zeros(50, 50, dtype=torch.uint8)
box = Mo.paste_tile(canvas, inst, img, mask, (0.0, 0.0, 60.0, 40.0), (0, 0, 30, 20), 3)
check(torch.allclose(box.double(), torch.tensor([10.0, 5, 20, 15], dtype=torch.float64)),
      "the whole image in a cell half its size: the pet's box halved")
check(set(inst.unique().tolist()) == {0, 3, 255} and inst[20:].max() == 0,
      "instance 3, its border 255, only in the cell")
check(canvas[:, 20:].abs().max() == 0 and canvas[:, :20, :30].abs().max() > 0, "the image drawn in the cell only")
c2 = torch.zeros(3, 64, 64)
i2 = torch.zeros(64, 64, dtype=torch.uint8)
Mo.paste_tile(c2, i2, img, mask, (0.0, 0.0, 60.0, 40.0), (2, 5, 62, 45), 1)
check(torch.allclose(c2[:, 5:45, 2:62], img, atol=1e-5), "a crop the size of the cell copies the pixels exactly")
c3 = torch.zeros(3, 50, 50)
i3 = torch.zeros(50, 50, dtype=torch.uint8)
b3 = Mo.paste_tile(c3, i3, img, mask, (10.0, 5.0, 50.0, 35.0), (10, 10, 50, 40), 2)
check(torch.allclose(b3.double(), torch.tensor([20.0, 15, 40, 35], dtype=torch.float64)),
      "a shifted crop moves the box")
ys, xs = torch.nonzero(i3 != 0, as_tuple=True)
check(xs.min().item() == 20 and xs.max().item() == 39 and ys.min().item() == 15, "the mask lands inside the box")

# the given mosaic, with the step written
m1, m2 = Mo.make_mosaic("val", 7), Mo.make_mosaic("val", 7)
check(torch.equal(m1["image"], m2["image"]) and torch.equal(m1["boxes"], m2["boxes"]), "the same mosaic every time")
check(m1["image"].dtype == torch.uint8 and tuple(m1["image"].shape) == (3, 160, 160), "a 160 x 160 uint8 image")
n = len(m1["boxes"])
check(n in (1, 4, 9) and len(m1["labels"]) == n and set(m1["inst"].unique().tolist()) <= set(range(n + 1)) | {255},
      "one box, label and instance number per cell")
good = True
for k in range(n):
    ys, xs = torch.nonzero(m1["inst"] == k + 1, as_tuple=True)
    if len(xs):
        b = m1["boxes"][k]
        good &= xs.min() >= b[0] - 1 and xs.max() + 1 <= b[2] + 1 and ys.min() >= b[1] - 1 and ys.max() + 1 <= b[3] + 1
check(good, "each instance's pixels lie in its box")
names = set(cv.pets("val").name)
check(all(nm in names for k in range(5) for nm in Mo.make_mosaic("val", k)["names"]), "val mosaics use val images")

report("test_mosaic")
