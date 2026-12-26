"""Tests of groups.py (Session 5). Run: make test (or python3 test_groups.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import groups as g  # noqa: E402

p = labdata.load_release()
toy = pd.DataFrame({
    "code": ["1", "2", "3", "4", "5", "6"],
    "food_group": pd.Categorical(["B", "A", "B", None, "B", "A"]),
    "food_subgroup": pd.Categorical(["b1", "a1", "b1", None, "b2", "a1"]),
    "brand": ["X", "Y", "x", "Z", "X", "Y"], "brand_key": ["x", "y", "x", "z", "x", "y"],
    "product_name": list("pqrstu"),
    "sugars": [10.0, 2.0, 30.0, 5.0, np.nan, 4.0], "nova_group": pd.array([4, 1, 4, None, 3, None], dtype="Int8")})

# 5.1
check_eq(g.group_sizes(toy).to_dict(), {"B": 3, "A": 2, "(no group)": 1}, "sizes of the toy groups")
gs = g.group_sizes(p)
check_eq(int(gs.sum()), len(p), "every product counted once")
check_eq(gs.head(3).to_dict(), {"(no group)": 5524, "Cereals and potatoes": 1314, "Sugary snacks": 1243},
         "the three largest groups")

# 5.2
gm = g.group_medians(toy, ["sugars"])
check_eq(gm["sugars"].to_dict(), {"A": 3.0, "B": 20.0}, "medians of the toy groups (NaN skipped)")
m = g.group_medians(p)
check_eq(m.shape, (11, 7), "11 groups, 7 nutrients")
check_eq(round(float(m.loc["Salty snacks", "salt"]), 3), 1.596, "median salt of salty snacks")

# 5.3
toy2 = toy.assign(energy_kcal=[1.0] * 6, salt=[0.5] * 6)
prof = g.group_profile(toy2)
check_eq(list(prof.columns), ["n", "energy", "sugars_median", "sugars_q90", "salt_median", "nova4"], "the names")
check_eq(prof["n"].to_dict(), {"A": 2, "B": 3}, "n counts rows, with or without values")
check_eq(prof["nova4"].to_dict(), {"A": 0.0, "B": 2 / 3}, "share of NOVA 4 among the known")
check_eq(round(float(prof.loc["B", "sugars_q90"]), 6), 28.0, "90th percentile of 10 and 30")
pp = g.group_profile(p)
check_eq(round(float(pp.loc["Sugary snacks", "nova4"]), 3), 0.866, "Sugary snacks: share of NOVA 4")

# 5.4
bn = g.brand_names(toy)
check_eq(bn.to_dict(), {"x": "X", "y": "Y", "z": "Z"}, "usual spellings")
check_eq(g.brand_names(pd.DataFrame({"brand_key": ["k", "k"], "brand": ["b", "a"]})).to_dict(), {"k": "a"},
         "a tie goes to the first in sorted order")
bnp = g.brand_names(p)
check_eq((bnp["yogabar"], bnp["mcvities"], bnp["haldirams"]), ("Yoga Bar", "McVitie's", "Haldiram's"),
         "three usual spellings")

# 5.5
bb = g.big_brands(toy, 2)
check_eq(bb.index.tolist(), ["x", "y"], "brands with at least two products")
check_eq(list(bb.columns), ["n", "sugars", "nova4", "name"], "the columns")
bbp = g.big_brands(p, 100)
check_eq(bbp["n"].to_dict(), {"amul": 311, "britannia": 289, "haldirams": 164, "cadbury": 134, "maggi": 123,
                              "parle": 114}, "brands with 100 products or more")

# 5.6
w = g.within_group(toy, "sugars")
check(w["diff"].round(6).tolist()[:3] == [-10.0, -1.0, 10.0], "differences from the subgroup median")
check(pd.isna(w.loc[3, "diff"]) and pd.isna(w.loc[4, "diff"]), "missing without a subgroup or a value")
check_eq(w["pct"].tolist()[:3], [0.5, 0.5, 1.0], "ranks within the subgroup")
wp = g.within_group(p, "sugars")
check_eq(int(wp["diff"].notna().sum()), 4788, "products compared with their subgroup")

# 5.7
t = g.top_per_group(toy, "sugars", 1)
check_eq(t["product_name"].tolist(), ["u", "r"], "the top product of each group")
tp = g.top_per_group(p, "sugars", 2)
check_eq(len(tp), 22, "two products in each of 11 groups")
check(tp.groupby("food_group", observed=True)["sugars"].apply(lambda s: s.is_monotonic_decreasing).all(),
      "largest first in each group")
report("test_groups")
