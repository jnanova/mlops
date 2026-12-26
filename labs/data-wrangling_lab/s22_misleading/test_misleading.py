"""Tests of misleading.py (Session 22). Run: make test (or python3 test_misleading.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, raises, report  # noqa: E402
import misleading as M  # noqa: E402

p = labdata.load_release()

# 22.1
check(math.isclose(M.lie_factor(100, 110), 1.0), "bars from zero: lie factor 1")
check(math.isclose(M.lie_factor(100, 110, 90), 10.0), "from 90: the 10% change looks like 100%")
check(math.isclose(M.lie_factor(476, 532, 450), (82 / 26 - 1) / (532 / 476 - 1)), "energy example")

# 22.2
v = pd.Series({"Biscuits and cakes": 476.0, "Chocolate products": 532.0})
fig = M.bars_two_ways(v, 450, "median energy (kcal per 100 g)")
a1, a2 = fc.axes(fig)
check_eq(fc.bar_heights(a1), [476.0, 532.0], "the bars")
check_eq(a1.get_ylim()[0], 0.0, "left: from zero")
check_eq(a2.get_ylim()[0], 450.0, "right: from the cut")
check_eq([a1.get_title(), a2.get_title()], ["lie factor 1.0", "lie factor 18.3"], "titles")

# 22.3
s = M.per_serving(p, "sugars")
ok = p["serving_unit"].isin(["g", "ml"]) & (p["serving_value"] > 0) & p["sugars"].notna()
check_eq(int(s.notna().sum()), int(ok.sum()), "known exactly where serving and sugars are known")
i = p.index[ok][0]
check(math.isclose(s[i], p.at[i, "sugars"] * p.at[i, "serving_value"] / 100), "the formula")
check(s[p["serving_value"] == 0].isna().all(), "a serving of 0 g gives no value")

# 22.4
t = M.rank_change(p, "sugars")
check_eq(list(t.columns), ["per_100g", "per_serving", "serving", "n", "rank_100g", "rank_serving"], "columns")
check((t["n"] >= 30).all(), "only subgroups of 30 or more")
check(t["per_100g"].is_monotonic_decreasing, "sorted by per 100 g")
check_eq(t.loc["Sweetened beverages", ["rank_100g", "rank_serving"]].tolist(), [8, 1], "sweet drinks: 8th, then 1st")
check_eq(int(t.loc["Sweetened beverages", "serving"]), 200, "a 200 ml serving")
check_eq(t.index[0], "Fruits", "per 100 g, Fruits first")

# 22.5, 22.6
df = pd.DataFrame({"a": [10.0, 20.0, 40.0], "b": [3.0, 3.0, 6.0]}, index=[2020, 2021, 2022])
check_eq(M.index_to(df, 2020).to_dict("list"), {"a": [100.0, 200.0, 400.0], "b": [100.0, 100.0, 200.0]}, "index")
check_eq(M.index_to(df, 2021).loc[2021].tolist(), [100.0, 100.0], "100 at the base")
fig = M.indexed_chart(df, 2020)
ax = fc.axes(fig)[0]
check_eq(len(ax.get_lines()), 3, "two lines and the line at 100")
check_eq(ax.get_ylabel(), "index (2020 = 100)", "y label")
check_eq(sorted(t.strip() for t in fc.texts(ax)), ["a", "b"], "lines labelled directly")
check(ax.get_legend() is None, "no legend")

# 22.7, 22.8
lo, hi = M.funnel_limits(0.5, [1, 100, 10000])
check(np.allclose(hi, [1.0, 0.598, 0.5098]), "upper limits, clipped at 1")
check(np.allclose(lo, [0.0, 0.402, 0.4902]), "lower limits, clipped at 0")
tab = pd.DataFrame({"n": [1, 4, 100, 400], "share": [1.0, 0.75, 0.62, 0.9]})
fig, out = M.funnel_plot(tab, 0.62, "share NOVA 4")
ax = fc.axes(fig)[0]
check_eq(out, 1, "only the big brand with 0.9 is outside")
check_eq(ax.get_xscale(), "log", "log x axis")
check_eq(fc.point_count(ax), 4, "one point per brand")

# 22.9
s = pd.Series([10.0, 20.0, 15.0, 30.0], index=pd.date_range("2024-01-01", periods=4, freq="QS"))
w = M.window_changes(s, 2)
check_eq(w.round(3).tolist(), [0.5, 0.5], "15/10 - 1 and 30/20 - 1")
check_eq(list(w.index), list(s.index[2:]), "indexed by the end of each window")

# 22.10
check(np.allclose(M.bubble_sizes([1, 2, 4], 400), [100, 200, 400]), "area proportional to the value")
check(np.allclose(M.bubble_sizes([1, 2, 4], 400, "radius"), [25, 100, 400]), "radius: area grows as the square")
raises(ValueError, M.bubble_sizes, [1, 2], 10, "diameter")

report("test_misleading")
