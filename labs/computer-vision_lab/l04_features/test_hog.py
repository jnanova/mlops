"""Tests of hog.py (Lab 4). Run: make test (or python3 test_hog.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
from skimage.feature import hog as skimage_hog  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import hog as Hg  # noqa: E402

torch.manual_seed(4)
j = torch.arange(12, dtype=torch.float64)

# 4.1
ramp = j.repeat(10, 1)                                  # brighter to the right
mag, ori = Hg.gradients(ramp)
check_eq(tuple(mag.shape), (10, 12), "the shape of mag")
check(torch.allclose(mag[:, 1:-1], torch.full((10, 10), 2.0, dtype=torch.float64)),
      "central differences are not halved: a ramp of 1 per pixel gives 2")
check(mag[:, 0].abs().max() == 0 and mag[:, -1].abs().max() == 0, "gx is 0 on the first and last column")
check(torch.all(ori[:, 1:-1] == 0), "brighter to the right: direction 0 degrees")
mag, ori = Hg.gradients(ramp.T.contiguous())
check(torch.allclose(ori[1:-1, :], torch.full_like(ori[1:-1, :], 90.0)), "brighter downwards: 90 degrees")
_, ori = Hg.gradients(-ramp)
check(torch.all(ori[:, 1:-1] == 0), "darker to the right is the same direction (unsigned): 0, not 180")
_, ori = Hg.gradients(j[:, None] + j[None, :])
check(torch.allclose(ori[1:-1, 1:-1], torch.full((10, 10), 45.0, dtype=torch.float64)), "a diagonal ramp: 45")
r = torch.rand(20, 30, dtype=torch.float64)
_, ori = Hg.gradients(r)
check(ori.min() >= 0 and ori.max() < 180, "directions lie in [0, 180)")

# 4.2
mag, ori = Hg.gradients(r)
h = Hg.cell_histograms(mag, ori, 8, 9)
check_eq(tuple(h.shape), (2, 3, 9), "cells of 8 x 8 in a 20 x 30 image (the rest is not used)")
check(torch.allclose(h.sum(2), mag[:16, :24].reshape(2, 8, 3, 8).mean((1, 3))),
      "the bins of a cell add up to the mean gradient length of the cell")
h = Hg.cell_histograms(torch.ones(4, 4, dtype=torch.float64), torch.full((4, 4), 20.0, dtype=torch.float64), 4, 9)
check(h[0, 0, 1] == 1.0 and h[0, 0].sum() == 1.0, "20 degrees opens bin 1 ([20, 40)), with no sharing")
h = Hg.cell_histograms(torch.ones(4, 4, dtype=torch.float64), torch.full((4, 4), 179.9, dtype=torch.float64), 4, 6)
check(h[0, 0, 5] == 1.0, "179.9 degrees is in the last bin")

# 4.3
for shape, cell, block, bins in (((50, 70), 8, 2, 9), ((48, 48), 6, 3, 12), ((33, 41), 4, 2, 8)):
    img = torch.rand(*shape, dtype=torch.float64)
    a = Hg.hog_features(img, cell, block, bins)
    b = skimage_hog(img.numpy(), orientations=bins, pixels_per_cell=(cell, cell), cells_per_block=(block, block),
                    block_norm="L2-Hys")
    check_eq(tuple(a.shape), b.shape, "the length of the vector for %s, cells of %d" % (shape, cell))
    check(a.shape == b.shape and np.abs(a.numpy() - b).max() < 1e-6, "equal to skimage.feature.hog for %s" % (shape,))
img = Hg.square_grey("samoyed_102", 96)
a = Hg.hog_features(img)
b = skimage_hog(img.numpy(), orientations=9, pixels_per_cell=(8, 8), cells_per_block=(2, 2), block_norm="L2-Hys")
check(np.abs(a.numpy() - b).max() < 1e-6, "equal to skimage.feature.hog on a photograph")
blocks = a.view(-1, 36)
check(torch.allclose(blocks.norm(dim=1), torch.ones(len(blocks), dtype=torch.float64), atol=1e-4),
      "each block has length 1 after L2-Hys")
check(Hg.hog_features(torch.full((32, 32), 0.5, dtype=torch.float64)).abs().max() == 0,
      "a flat image has no gradients: all zeros, not a division by zero")
check_eq(tuple(Hg.hog_split(["samoyed_102", "Bengal_101"], 64).shape), (2, 7 * 7 * 36), "hog_split of two images")

report("test_hog")
