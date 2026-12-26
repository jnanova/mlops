"""Tests of uncertainty.py (Session 23). Run: make test (or python3 test_uncertainty.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import uncertainty as U  # noqa: E402

p = labdata.load_release()

# 23.1
x = pd.Series([1.0, 2.0, 3.0, np.nan, 10.0])
bm = U.bootstrap_medians(x, 500, 1)
check_eq(bm.shape, (500,), "one median per resample")
rng = np.random.default_rng(1)
idx = rng.integers(0, 4, size=(500, 4))
check(np.array_equal(bm, np.median(np.array([1.0, 2.0, 3.0, 10.0])[idx], axis=1)), "the same draws as the recipe")
check(set(np.unique(bm)) <= {1.0, 1.5, 2.0, 2.5, 3.0, 5.5, 6.0, 6.5, 10.0}, "medians of four values from x")
check(np.array_equal(U.bootstrap_medians(x, 50, 3), U.bootstrap_medians(x, 50, 3)), "the seed fixes the result")

# 23.2
check(np.allclose(U.percentile_interval(np.arange(101.0)), (2.5, 97.5)), "the middle 95%")
check(np.allclose(U.percentile_interval(np.arange(101.0), 0.5), (25.0, 75.0)), "the middle 50%")
check_eq(type(U.percentile_interval(np.arange(9.0))[0]), float, "plain floats")

# 23.3, 23.4
t = U.interval_table(p, "salt", "food_subgroup", min_n=40, b=400)
check_eq(list(t.columns), ["n", "median", "lo", "hi"], "columns")
check(((t["lo"] <= t["median"]) & (t["median"] <= t["hi"])).all(), "each median inside its interval")
check((t["n"] >= 40).all() and t["median"].is_monotonic_decreasing, "big groups, sorted")
check_eq(t.index[0], "Salty and fatty products", "the saltiest subgroup first")
check(t.loc["Salty and fatty products", "hi"] - t.loc["Salty and fatty products", "lo"] >
      5 * (t.loc["Bread", "hi"] - t.loc["Bread", "lo"]), "a wide interval for a mixed subgroup")
fig = U.interval_plot(t, "salt (g per 100 g)")
ax = fc.axes(fig)[0]
check_eq(fc.point_count(ax), len(t), "one dot per group")
check_eq(ax.get_yticklabels()[-1].get_text(), "Salty and fatty products (n = %d)" % t["n"].iloc[0], "top label")

# 23.5
d, lo, hi = U.difference_interval([1.0, 2.0, 3.0] * 20, [2.0, 3.0, 4.0] * 20, b=400)
check_eq(d, 1.0, "the difference of the medians")
check(lo <= 1.0 <= hi, "inside its interval")
a = p.loc[p["food_subgroup"] == "Biscuits and cakes", "sugars"]
b = p.loc[p["food_subgroup"] == "Sweets", "sugars"]
d, lo, hi = U.difference_interval(a, b, b=400)
check(lo > 0, "sweets have more sugar than biscuits: the interval is above 0")

# 23.6, 23.7, 23.8
s = U.simpson_table(p, "salt", 3, 4, "food_group")
check_eq(list(s.columns), ["median_a", "median_b", "n_a", "n_b", "b_higher"], "columns")
check_eq(s.index[-1], "all", "the overall row last")
check_eq(bool(s.loc["all", "b_higher"]), False, "overall, NOVA 4 is less salty")
check_eq(int(s.drop(index="all")["b_higher"].sum()), 8, "within 8 groups, NOVA 4 is saltier")
check_eq(len(s) - 1, 10, "10 groups have both kinds")
known = p.dropna(subset=["salt", "food_group"])
check_eq(int(s.loc["all", "n_a"] + s.loc["all", "n_b"]), int(known["nova_group"].isin([3, 4]).sum()),
         "all: every product of the two kinds with a group")
m = U.mix_table(p, "food_group", "nova_group", [3, 4])
check(np.allclose(m.sum(), 1.0), "each column adds up to 1")
check_eq(m[4].idxmax(), "Sugary snacks", "NOVA 4 is mostly sugary snacks")
check(m.loc["Salty snacks", 3] > 3 * m.loc["Salty snacks", 4], "salty snacks: a bigger share of NOVA 3")
fig = U.simpson_plot(s, 3, 4, "median salt (g per 100 g)")
ax = fc.axes(fig)[0]
check_eq(ax.get_yticklabels()[-1].get_text(), "all", "all at the top")
check_eq(fc.point_count(ax), 2 * len(s), "two dots per row")

# 23.9
fig, ax = plt.subplots()
ax.bar(["a", "b"], [476, 532])
ax.set_ylim(450, 540)
check_eq(U.chart_lint(fig), ["axes 1: no x label", "axes 1: no y label", "axes 1: bars do not start at 0",
                             "no title"], "every problem of a bad bar chart")
ax.set_ylim(0, 540)
ax.set_xlabel("group")
ax.set_ylabel("kcal")
ax.set_title("t")
check_eq(U.chart_lint(fig), [], "a clean chart")
ax.twinx().plot([0, 1], [1, 2])
check_eq(U.chart_lint(fig), ["axes 2: no y label", "axes 2: a second y axis"], "a second y axis")
fig, ax = plt.subplots()
ax.pie([1, 1, 1, 1, 1, 1])
fig.suptitle("six")
check_eq(U.chart_lint(fig), ["pie with more than 5 slices"], "a pie of six")
fig, ax = plt.subplots()
ax.barh(["a", "b"], [3, 4])
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("t")
check_eq(U.chart_lint(fig), [], "horizontal bars from 0")
plt.close("all")

report("test_uncertainty")
