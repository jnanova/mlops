"""Tests of distributions.py (Session 14). Run: make test (or python3 test_distributions.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import distributions as D  # noqa: E402

p = labdata.load_release()
x = pd.Series([1.0, 2, 3, 4, 5, 6, 7, 8, np.nan])

# 14.1
check(abs(D.fd_width(x) - 2 * 3.5 / 8 ** (1 / 3)) < 1e-12, "the width of a small sample")
check_eq(D.fd_bins(x), 2, "ceil(7 / 3.5) bins")
check_eq(D.fd_bins(p["sugars"]), 54, "bins for the sugars of Release 1")

# 14.2
v, q = D.ecdf([3.0, 1.0, np.nan, 2.0, 2.0])
check_eq(v.tolist(), [1.0, 2.0, 2.0, 3.0], "sorted values, missing dropped")
check_eq(q.tolist(), [0.25, 0.5, 0.75, 1.0], "proportions")
v, q = D.ecdf(p["salt"])
check_eq(round(float(np.interp(1.5, v, q)), 2), 0.78, "about 78% of products have at most 1.5 g of salt")

# 14.3
grid = np.linspace(-4, 4, 801)
d = D.kde([0.0], grid, 1.0)
check(abs(d[400] - 1 / np.sqrt(2 * np.pi)) < 1e-12, "one value: the normal density at its centre")
check(abs(np.trapezoid(D.kde([0.0, 1.0, 1.5], grid * 3, 0.5), grid * 3) - 1) < 1e-3, "the density integrates to 1")
g2 = np.linspace(0, 900, 5)
from scipy.stats import gaussian_kde  # noqa: E402
e = p["energy_kcal"].to_numpy()
ref = gaussian_kde(e, bw_method=40 / e.std(ddof=1))(g2)
check(np.allclose(D.kde(e, g2, 40), ref), "the same as scipy's gaussian_kde")

# 14.4
s = D.robust_summary(pd.Series([1.0, 2, 3, 4, 100]))
check_eq(list(s.index), ["n", "mean", "median", "sd", "iqr", "mad", "skew"], "the names")
check_eq((s["n"], s["mean"], s["median"], s["iqr"], s["mad"]), (5, 22.0, 3.0, 2.0, 1.0), "a sample with an outlier")
ss = D.robust_summary(p["salt"])
check(ss["mean"] > ss["median"] and ss["skew"] > 3, "salt is skewed to the right")

# 14.5 to 14.7
fig = D.bins_compared(p["sugars"], "sugars")
axs = fc.axes(fig)
check_eq([a.get_title() for a in axs], ["5 bins", "54 bins", "300 bins"], "three numbers of bins")
check_eq([len(fc.bar_heights(a)) for a in axs], [5, 54, 300], "the bars")
fig = D.ecdf_by_group(p, "salt", ["Salty snacks", "Sugary snacks"])
ax = fc.axes(fig)[0]
check_eq(len(ax.lines), 2, "two step lines")
check_eq([t.get_text() for t in ax.get_legend().get_texts()], ["Salty snacks", "Sugary snacks"], "the legend")
check_eq(ax.lines[0].get_drawstyle(), "steps-post", "steps")
fig = D.box_and_violin(p, "sugars", "food_group", ["Beverages", "Sugary snacks", "Salty snacks"])
a1, a2 = fc.axes(fig)
check_eq([t.get_text() for t in a1.get_xticklabels()], ["Beverages", "Sugary snacks", "Salty snacks"], "the order")
check(a1.get_shared_y_axes().joined(a1, a2), "a shared y axis")
report("test_distributions")
