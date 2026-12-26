"""Tests of review2.py (Session 24). Run: make test (or python3 test_review2.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import review2 as R  # noqa: E402
import uncertainty  # noqa: E402

p = labdata.load_release()
G = ["Beverages", "Cereals and potatoes", "Milk and dairy products", "Salty snacks", "Sugary snacks"]

# 24.1
s = R.grade_shares(p, G)
check_eq(list(s.columns), ["a", "b", "c", "d", "e", "n"], "columns")
check_eq(list(s.index), G, "rows in the order asked")
check(np.allclose(s[R.GRADES].sum(axis=1), 1.0), "each row adds up to 1")
graded = p.loc[p["food_group"] == "Sugary snacks", "nutriscore_grade"].notna().sum()
check_eq(int(s.loc["Sugary snacks", "n"]), int(graded), "n: products with a grade")
check_eq(round(float(s.loc["Sugary snacks", "e"]), 3), 0.8, "four in five sugary snacks are graded e")

# 24.2
fig = R.grade_chart(s, "Nutri-Score grades by food group")
ax = fc.axes(fig)[0]
check_eq(len(ax.patches), 5 * len(G), "five segments per bar")
check(ax.get_legend() is None, "no legend")
check_eq(ax.get_yticklabels()[0].get_text(), "Beverages (n = %d)" % s.loc["Beverages", "n"], "first row at the top")
check(ax.yaxis_inverted(), "the first row at the top")
small = int((s[R.GRADES] < 0.08).sum().sum())
check_eq(len(fc.texts(ax)), 5 * len(G) - small, "every segment of 8% or more is labelled")
check_eq(uncertainty.chart_lint(fig), [], "passes the checklist")

# 24.3
subs = ["Sweetened beverages", "Biscuits and cakes", "Milk and yogurt", "Ice cream", "Sweets"]
fig = R.serving_chart(p, subs, "Sugars per serving", b=300)
ax = fc.axes(fig)[0]
check_eq(fc.point_count(ax), 5, "five subgroups")
check(ax.get_yticklabels()[-1].get_text().startswith("Sweetened beverages"), "sweet drinks at the top")
check_eq(uncertainty.chart_lint(fig), [], "passes the checklist")

# 24.4
fig = R.growth_chart(p, ["Sugary snacks", "Milk and dairy products"], 2018, 2026, 2022, "Products added")
ax = fc.axes(fig)[0]
x, y = fc.line_data(ax)[1]
check_eq(list(x), list(range(2018, 2027)), "a point per year")
check_eq(float(y[list(x).index(2022)]), 100.0, "100 at the base")
check(any(t.startswith("last year: to 27 Nov 2026") for t in fc.texts(ax)), "the partial year is said")
hollow = [ln for ln in ax.get_lines() if ln.get_markerfacecolor() == "white"]
check_eq(len(hollow), 2, "the last points hollow")
check_eq(uncertainty.chart_lint(fig), [], "passes the checklist")

report("test_review2")
