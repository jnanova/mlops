"""Tests of images.py (Lab 1). Run: make test (or python3 test_images.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.colors as mcolors  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import cv  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import images as I  # noqa: E402

rng = np.random.default_rng(1)
img = cv.read_rgb("Abyssinian_1")

# given
f = I.to_float(np.array([0, 51, 255], np.uint8))
check(f.dtype == np.float32 and np.allclose(f, [0.0, 0.2, 1.0]), "0, 51, 255 -> 0, 0.2, 1 as float32")
check_eq(I.to_uint8(np.array([-0.2, 0.5, 0.999, 1.7])).tolist(), [0, 128, 255, 255], "rounded and clipped")

# 1.1
y = I.luma(img)
check_eq(y.shape, img.shape[:2], "one grey value per pixel")
pil = np.asarray(Image.fromarray(img).convert("L")).astype(int)
check(np.abs(np.rint(y) - pil).max() <= 1 and (np.rint(y) == pil).mean() > 0.99,
      "rounded, equal to Pillow's grey ('L') for over 99% of the pixels, never more than 1 apart")
check(abs(I.luma(np.array([0, 255, 0])) - 149.685) < 1e-9, "pure green: 0.587 x 255")

# 1.2, 1.3
check(abs(I.srgb_to_linear(0.5) - 0.21404114) < 1e-7, "sRGB 0.5 is 21.4% of the light of white")
check(abs(I.srgb_to_linear(0.02) - 0.02 / 12.92) < 1e-12, "the straight part near black")
x = np.linspace(0, 1, 1001)
check(np.allclose(I.linear_to_srgb(I.srgb_to_linear(x)), x, atol=1e-9), "linear_to_srgb undoes srgb_to_linear")
check(np.all(np.diff(I.srgb_to_linear(x)) > 0), "the curve rises everywhere")

# 1.4
rgb = rng.random((500, 3))
rgb[:20] = rgb[:20, :1]                              # some greys
rgb[20:40, 1] = rgb[20:40, 0]                        # ties of red and green
check(np.allclose(I.rgb_to_hsv(rgb), mcolors.rgb_to_hsv(rgb), atol=1e-12), "equal to matplotlib's rgb_to_hsv")
check(np.allclose(I.rgb_to_hsv(np.array([[1.0, 0, 0], [0, 1, 0], [0, 0, 1]]))[:, 0], [0, 1 / 3, 2 / 3]),
      "red, green and blue at hues 0, 1/3, 2/3")
check(I.rgb_to_hsv(np.zeros((2, 2, 3))).shape == (2, 2, 3), "works on an image")

# 1.5
h = I.histogram(np.array([[0, 0, 1], [3, 3, 3]], np.uint8))
F = I.cdf(h)
check(abs(F[0] - 2 / 6) < 1e-12 and abs(F[2] - 3 / 6) < 1e-12 and F[255] == 1.0, "the share at or below each level")

# 1.6
g = np.array([[50, 50, 100], [100, 100, 200]], np.uint8)
check_eq(I.equalise(g).tolist(), [[0, 0, 191], [191, 191, 255]], "levels 50, 100, 200 -> 0, 191, 255")
grey = np.rint(I.luma(img)).astype(np.uint8)
e = I.equalise(grey)
Fe = I.cdf(I.histogram(e))
check(e.dtype == np.uint8 and e.min() == 0 and e.max() == 255, "uint8 from 0 to 255")
check(np.abs(Fe - np.linspace(0, 1, 256)).max() < 0.05, "the cdf after equalisation is close to a straight line")
check(np.array_equal(I.equalise(np.full((3, 3), 7, np.uint8)), np.full((3, 3), 7)), "one level: unchanged")

# 1.7
v = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
check(np.allclose(I.adjust(v), v), "the identity by default")
check(np.allclose(I.adjust(v, brightness=0.1), [0.1, 0.35, 0.6, 0.85, 1.0]), "brightness adds, then clips")
check(np.allclose(I.adjust(v, contrast=2.0), [0, 0, 0.5, 1, 1]), "contrast stretches about 0.5")
check(np.allclose(I.adjust(v, gamma=2.0), v ** 2), "gamma raises to a power")
check(np.allclose(I.adjust(v, brightness=-0.3, contrast=1.5, gamma=0.5),
                  np.clip((v - 0.5) * 1.5 + 0.5 - 0.3, 0, 1) ** 0.5), "in the order contrast, brightness, gamma")

# 1.8
two = np.concatenate([np.full(600, 40), np.full(400, 200)]).astype(np.uint8)
t = I.otsu(two)
check(41 <= t <= 200, "two levels are split between them")
check_eq(t, 41, "and the smallest best threshold is returned")
noisy = np.clip(np.concatenate([rng.normal(60, 10, 5000), rng.normal(170, 15, 3000)]), 0, 255).astype(np.uint8)
check(100 <= I.otsu(noisy) <= 125, "two humps: the threshold falls between them")

# 1.9
ims = [rng.integers(0, 256, (h_, w_, 3), dtype=np.uint8) for h_, w_ in ((10, 12), (7, 5), (20, 3))]
allpix = np.concatenate([a.reshape(-1, 3) for a in ims]).astype(np.float64) / 255
m, s = I.channel_stats(iter(ims))
check(np.allclose(m, allpix.mean(0)) and np.allclose(s, allpix.std(0)), "the mean and std of every pixel, by sums")

report("test_images")
