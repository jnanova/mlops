"""Tests of compare.py (Session 16). Run: make test (or python3 test_compare.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import compare as C  # noqa: E402

p = labdata.load_release()

# 16.1
toy = pd.DataFrame({"g": list("aaaabbb"), "v": [1.0, 2, 3, 4, 10, 20, np.nan]})
st = C.group_stats(toy, "v", "g", min_n=2)
check_eq(list(st.columns), ["n", "q1", "median", "q3"], "the columns")
check_eq(st.index.tolist(), ["a", "b"], "sorted by median")
check_eq(st.loc["a"].tolist(), [4, 1.75, 2.5, 3.25], "the numbers of a")
check_eq(C.group_stats(toy, "v", "g", min_n=3).index.tolist(), ["a"], "b has only 2 values")
sp = C.group_stats(p, "sugars", "food_subgroup", 40)
check_eq(len(sp), 22, "subgroups with 40 values of sugars")
check(sp["median"].is_monotonic_increasing, "sorted")

# 16.2
fig = C.dot_interval(sp, "sugars")
ax = fc.axes(fig)[0]
check_eq(fc.point_count(ax), 22, "one dot per subgroup")
check_eq([t.get_text() for t in ax.get_yticklabels()][-1], "%s (%d)" % (sp.index[-1], sp["n"].iloc[-1]),
         "the top label")
check_eq(fc.labels(ax)[0], "sugars", "the x label")

# 16.3
groups = ["Beverages", "Sugary snacks", "Salty snacks"]
fig = C.small_multiples(p, "sugars", "food_group", groups, np.arange(0, 101, 5))
axs = fc.axes(fig)
check_eq(len(axs), 3, "one Axes per group")
check_eq([fc.texts(a)[0] for a in axs], groups, "named inside")
check(axs[0].get_shared_x_axes().joined(axs[0], axs[2]), "one x scale")
in_range = p.loc[p["food_group"] == "Sugary snacks", "sugars"].between(0, 100).sum()
check_eq(int(sum(fc.bar_heights(axs[1]))), int(in_range), "every sugary snack in a bin")

# 16.4
t = pd.DataFrame({"x": [0.2, 0.5], "y": [0.8, 0.5]}, index=["A", "B"])
fig = C.stacked_shares(t, ["red", "blue"])
ax = fc.axes(fig)[0]
bars = [b for b in ax.patches]
check_eq([round(b.get_x(), 6) for b in bars], [0.0, 0.0, 0.2, 0.5], "segments start where the last ended")
check_eq(ax.get_xlim(), (0.0, 1.0), "from 0 to 1")

# 16.5
fig = C.jitter_strip(p, "salt", "food_group", ["Salty snacks", "Beverages"], seed=3)
ax = fc.axes(fig)[0]
n = int(p.loc[p["food_group"].isin(["Salty snacks", "Beverages"]), "salt"].notna().sum())
check_eq(fc.point_count(ax), n, "every product a point")
xs = np.concatenate([c.get_offsets()[:, 0] for c in ax.collections if len(c.get_offsets())])
check(np.all(np.abs(xs - np.round(xs)) <= 0.25), "spread at most 0.25 sideways")
report("test_compare")
