"""Tests of dash.py (Session 26). Run: make test (or python3 test_dash.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import dash as D  # noqa: E402
import filters  # noqa: E402

p = labdata.load_release()
q = filters.filter_products(p, ["Sugary snacks", "Salty snacks"])

check_eq(D.axis_title("salt"), "salt (g per 100 g)", "axis title")
check_eq(D.axis_title("energy_kcal"), "energy_kcal (kcal per 100 g)", "axis title of energy")

# 26.1
t = D.subgroup_table(q)
check_eq(list(t.columns), ["products", "energy_kcal", "sugars", "salt", "nova4"], "columns")
check_eq(int(t["products"].sum()), int(q["food_subgroup"].notna().sum()), "every product with a subgroup")
check(t["products"].is_monotonic_decreasing, "largest first")
bc = q[q["food_subgroup"] == "Biscuits and cakes"]
check_eq(float(t.loc["Biscuits and cakes", "sugars"]), float(bc["sugars"].median()), "a median")
n4 = bc["nova_group"].dropna()
check(np.isclose(t.loc["Biscuits and cakes", "nova4"], (n4 == 4).mean()), "share of NOVA 4 among the known")

# 26.2
fig = D.scatter_chart(q, "carbohydrates", "fat")
check_eq([tr.name for tr in fig.data], sorted(q["food_group"].astype(str).unique()), "a trace per group, sorted")
check_eq(sum(len(tr.x) for tr in fig.data), len(q), "every product")
check_eq(fig.layout.xaxis.title.text, "carbohydrates (g per 100 g)", "x title with the unit")
check_eq(fig.data[0].marker.color, D.PALETTE[0], "Okabe-Ito")

# 26.3, 26.4
r = D.with_reference(q, p, "sugars")
check_eq(list(r.columns), ["sugars", "set"], "columns")
check_eq(int((r["set"] == "selection").sum()), int(q["sugars"].notna().sum()), "the selection")
check_eq(int((r["set"] == "all products").sum()), int(p["sugars"].notna().sum()), "all products")
check_eq(r["set"].iloc[0], "selection", "the selection first")
check(r.index.equals(__import__("pandas").RangeIndex(len(r))), "index reset")
fig = D.ecdf_chart(q, p, "sugars")
check_eq([tr.name for tr in fig.data], ["selection", "all products"], "two curves")
check_eq(fig.data[1].marker.color if fig.data[1].marker.color else fig.data[1].line.color, "#999999", "all in grey")
check_eq(fig.layout.yaxis.title.text, "share of products at or below", "y title")

report("test_dash")
