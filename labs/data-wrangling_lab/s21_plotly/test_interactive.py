"""Tests of interactive.py (Session 21). Run: make test (or python3 test_interactive.py)."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import interactive as I  # noqa: E402

p = labdata.load_release()

# 21.1
fig = I.scatter_px(p)
check_eq([t.name for t in fig.data], I.GROUP_ORDER, "one trace per group, in order")
check({t.type for t in fig.data} <= {"scatter", "scattergl"}, "scatter traces (WebGL for many points)")
n = int(p["food_group"].isin(I.GROUP_ORDER).sum())
check_eq(sum(len(t.x) for t in fig.data), n, "every product of the groups")
t0 = fig.data[0]
check("hovertext" in t0 and t0.hovertext is not None and len(t0.hovertext) == len(t0.x), "named on hover")
check("brand" in t0.hovertemplate and "energy_kcal" in t0.hovertemplate, "brand and energy on hover")
check_eq(fig.layout.xaxis.title.text, "carbohydrates", "x is carbohydrates")

check_eq([t.marker.color for t in fig.data], I.PALETTE[:len(I.GROUP_ORDER)], "Okabe-Ito colours, in order")

# 21.2
fig = I.hist_px(p, "sugars", ["Beverages", "Sugary snacks"])
types = [t.type for t in fig.data]
check_eq(sorted(set(types)), ["box", "histogram"], "histograms and boxes")
check_eq(fig.layout.barmode, "overlay", "overlaid")

# 21.3
fig = I.box_px(p, "salt", "Salty snacks")
check_eq({t.type for t in fig.data}, {"box"}, "box traces")
order = list(fig.layout.yaxis.categoryarray)
med = p[p["food_group"] == "Salty snacks"].groupby("food_subgroup", observed=True)["salt"].median()
check_eq(order, med.sort_values().index.tolist(), "subgroups by median, the smallest at the bottom")
check_eq(fig.data[0].boxpoints, "outliers", "outliers shown")

# 21.4
fig = I.tidy_look(I.scatter_px(p), "Fat and carbohydrates")
check_eq(fig.layout.title.text, "Fat and carbohydrates", "the title")
check_eq(fig.layout.font.size, 13, "the font size")
check_eq(fig.layout.legend.title.text, "food group", "the legend's title")

# 21.5
with tempfile.TemporaryDirectory() as d:
    path = I.save_html(fig, os.path.join(d, "x", "scatter.html"))
    html = open(path, encoding="utf-8").read()
    check(html.lstrip().lower().startswith("<html") or "<html" in html[:200].lower(), "a complete page")
    check(os.path.getsize(path) > 3_000_000 and "cdn.plot.ly" not in html[:5000], "plotly's JavaScript inside")
report("test_interactive")
