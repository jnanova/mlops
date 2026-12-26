"""Tests of filters.py (Lab 2). Run: make test (or python3 test_filters.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from scipy import ndimage  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import filters as Fi  # noqa: E402

rng = np.random.default_rng(2)
x = torch.from_numpy(rng.random((23, 31)))

# 2.1
k = torch.tensor([[1.0, 2, 0, -1, 0], [0, -1, 3, 0, 1], [1, 1, 1, 0, 0]])
c = Fi.correlate(x, k)
check_eq(tuple(c.shape), (23, 31), "same size as the image")
check(torch.allclose(c, F.conv2d(x[None, None], k[None, None].double(), padding=(1, 2))[0, 0]),
      "equal to F.conv2d with zero padding (PyTorch's 'convolution' is a correlation)")
check(np.allclose(c.numpy(), ndimage.correlate(x.numpy(), k.numpy(), mode="constant")), "equal to scipy's correlate")
flip = Fi.correlate(x, k.flip(0, 1))
check(np.allclose(flip.numpy(), ndimage.convolve(x.numpy(), k.numpy(), mode="constant")),
      "with the kernel turned half a turn, a correlation is a convolution")

# 2.2
g = Fi.gaussian_kernel1d(1.0)
check_eq(len(g), 7, "sigma 1: radius 3, seven taps")
check(abs(g.sum().item() - 1) < 1e-12 and torch.allclose(g, g.flip(0)), "sums to 1, symmetric")
check(abs(g[3].item() / g[2].item() - np.exp(0.5)) < 1e-12, "the ratio of neighbours is exp(1/2) at the centre")
check_eq(len(Fi.gaussian_kernel1d(2.5)), 17, "sigma 2.5: radius int(8.0) = 8")

# 2.3
b = Fi.gaussian_blur(x, 1.5)
check(np.allclose(b.numpy(), ndimage.gaussian_filter(x.numpy(), 1.5, mode="mirror", truncate=3.0)),
      "equal to scipy's gaussian_filter (mode mirror, truncate 3)")
g2 = Fi.gaussian_kernel1d(1.5)
full = F.conv2d(F.pad(x[None, None], (5, 5, 5, 5), mode="reflect"), torch.outer(g2, g2)[None, None])[0, 0]
check(torch.allclose(b, full), "two 1-D passes equal one pass of the 2-D kernel")
check(abs(Fi.gaussian_blur(torch.ones(9, 9, dtype=torch.float64), 1.0) - 1).max() < 1e-12, "a flat image stays flat")

# 2.4
sp = x.clone()
sp[rng.random(x.shape) < 0.1] = 1.0
m = Fi.median_filter(sp, 3)
check(np.allclose(m.numpy(), ndimage.median_filter(sp.numpy(), 3, mode="mirror")), "equal to scipy's median_filter")
check(np.allclose(Fi.median_filter(x, 5).numpy(), ndimage.median_filter(x.numpy(), 5, mode="mirror")), "size 5")

# 2.5
gx, gy = Fi.sobel(x)
check(np.allclose(gx.numpy(), ndimage.sobel(x.numpy(), axis=1, mode="mirror")), "gx equal to scipy's sobel along x")
check(np.allclose(gy.numpy(), ndimage.sobel(x.numpy(), axis=0, mode="mirror")), "gy equal to scipy's sobel along y")
ramp = torch.arange(10.0, dtype=torch.float64).repeat(8, 1)
rx, ry = Fi.sobel(ramp)
check(torch.allclose(rx[:, 1:-1], torch.full_like(rx[:, 1:-1], 8.0)) and ry.abs().max() == 0,
      "a ramp rising by 1 to the right: gx = 8 inside, gy = 0")

# 2.6
step = torch.zeros(9, 12, dtype=torch.float64)
step[:, 6:] = 1.0
sx, sy = Fi.sobel(step)
n = Fi.nonmax_suppress(sx, sy)
cols = torch.nonzero(n[3])
check(cols.view(-1).tolist() == [6], "a vertical step between columns 5 and 6: a line one pixel wide")
diag = torch.from_numpy((np.add.outer(np.arange(12), np.arange(12)) > 11).astype(float))
dx, dy = Fi.sobel(diag)
nd = Fi.nonmax_suppress(dx, dy)
inside = nd[2:-2, 2:-2] > 0
check(0 < inside.sum() <= 16 and (inside.sum(1) <= 2).all(), "a diagonal edge is thinned to a staircase line")
check(n[0].abs().max() == 0 and n[:, 0].abs().max() == 0, "the border is 0")

# 2.7
s = torch.tensor([[0, 0, 0, 0, 0, 0], [0, 5, 3, 3, 0, 2], [0, 0, 0, 3, 0, 2], [0, 0, 0, 0, 0, 0]],
                 dtype=torch.float64)
h = Fi.hysteresis(s, 2.5, 4.5)
check_eq(h.int().tolist(), [[0, 0, 0, 0, 0, 0], [0, 1, 1, 1, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0]],
         "weak pixels joined to the strong one are kept; the separate weak piece is not")
check(h.dtype == torch.bool, "a bool map")

# 2.8
sq = torch.zeros(40, 40, dtype=torch.float64)
sq[10:30, 12:28] = 1.0
e = Fi.canny(sq, 1.0, 0.1, 0.3)
check(e.dtype == torch.bool and 60 <= e.sum() <= 76, "a square of 20 x 16: one thin outline (68 pixels)")
check(not e[15:25, 17:23].any() and not e[:5].any(), "nothing inside the square or far from it")

# 2.9
zone = torch.from_numpy(np.cos(np.add.outer(np.arange(64) ** 2, np.arange(64) ** 2) * np.pi / 64))
d0 = Fi.downsample(zone, 4, smooth=False)
d1 = Fi.downsample(zone, 4, smooth=True)
check_eq(tuple(d0.shape), (16, 16), "64 / 4 = 16")
check(torch.allclose(d0, zone[2::4, 2::4]), "the pixel in the middle of each block")
check(d1.abs().mean() < 0.5 * d0.abs().mean(), "smoothing removes most of the fine detail that would alias")

# 2.10
p = Fi.pyramid(torch.from_numpy(rng.random((64, 48))), 4)
check_eq([tuple(a.shape) for a in p], [(64, 48), (32, 24), (16, 12), (8, 6)], "each level half the size")
check(all(p[i + 1].std() < p[i].std() for i in range(3)), "noise fades level by level")

report("test_filters")
