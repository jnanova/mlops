"""Tests of colour.py (Session 20). Run: make test (or python3 test_colour.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import labplot  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import colour as C  # noqa: E402

# 20.1
check(np.allclose(C.to_linear([0.0, 1.0]), [0.0, 1.0]), "black and white stay")
check(abs(C.to_linear([0.5])[0] - 0.21404) < 1e-5, "mid grey is about 21% of the light")
check(abs(C.to_linear([0.04])[0] - 0.04 / 12.92) < 1e-12, "the straight part near black")
check(np.allclose(C.to_srgb(C.to_linear(np.linspace(0, 1, 11))), np.linspace(0, 1, 11)), "there and back")

# 20.2
rgb = np.array([[1.0, 0, 0], [0, 1.0, 0], [1.0, 1.0, 1.0]])
check(np.allclose(C.simulate(rgb, "normal"), rgb), "normal vision changes nothing")
d = C.simulate(rgb, "deutan")
check(np.allclose(d[2], 1, atol=1e-5), "white stays white")
check(np.abs(d[0] - d[1]).max() < 0.4, "red and green come close for deuteranopia")
g = C.simulate(rgb, "grey")
check(np.allclose(g[:, 0], g[:, 1]) and np.allclose(g[:, 1], g[:, 2]), "grey has three equal parts")
check(abs(g[1, 0] - C.to_srgb(0.7152)) < 1e-12, "pure green prints as the grey of its luminance")

# 20.3
check_eq(round(C.min_delta_e(["#000000", "#FFFFFF"]), 3), 100.0, "black and white: Delta E 100")
check_eq(round(C.min_delta_e(["red", "red", "blue"]), 6), 0.0, "two equal colours")
check(C.min_delta_e(["#FF0000", "#00FF00"], "deutan") < C.min_delta_e(["#FF0000", "#00FF00"]) / 3,
      "red and green: much closer for deuteranopia")

# 20.4
pal = {"lab": labplot.PALETTE, "two": ["#000000", "#FFFFFF"]}
t = C.palette_table(pal)
check_eq(list(t.columns), C.KINDS, "one column per kind of reader")
check_eq(list(t.index), ["lab", "two"], "one row per palette")
check(t.loc["lab", "deutan"] > 15, "the lab's palette stays apart for deuteranopia")
check(t.loc["lab", "grey"] < 5, "but not in grey")

# 20.5
import matplotlib.pyplot as plt  # noqa: E402
fig, ax = plt.subplots()
ax.plot([0, 1, 2], [1, 2, 3], label="up")
ax.plot([0, 1, 2], [3, 2, 1], label="down")
ax.plot([0, 2], [2, 2], label="_hidden")
ax.legend()
C.direct_labels(ax)
check_eq(sorted(t.get_text() for t in ax.texts), ["down", "up"], "named at their ends")
check_eq(sorted(t.get_position()[1] for t in ax.texts), [1, 3], "at the last points")
check(ax.get_legend() is None, "no legend")
check_eq({t.get_text(): t.get_color() for t in ax.texts}["up"], ax.lines[0].get_color(), "in the line's colour")
fig2, ax2 = plt.subplots()
ax2.plot([0, 1], [0, 10], label="a")
ax2.plot([0, 1], [0, 10.1], label="b")
ax2.set_ylim(0, 20)
C.direct_labels(ax2, gap=0.05)
ys = sorted(t.get_position()[1] for t in ax2.texts)
check(abs(ys[0] - 10) < 1e-9 and abs(ys[1] - 11) < 1e-9, "close labels moved apart by gap of the y range")
report("test_colour")
