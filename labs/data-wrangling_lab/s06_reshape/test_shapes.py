"""Tests of shapes.py (Session 6). Run: make test (or python3 test_shapes.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import shapes as s  # noqa: E402

p = labdata.load_release()
toy = pd.DataFrame({"code": list("123456"), "food_group": pd.Categorical(list("AABBBC")),
                    "food_subgroup": pd.Categorical(["a1", "a2", "b1", "b1", "b2", "c1"]),
                    "nova_group": pd.array([4, 1, 4, 4, None, 3], dtype="Int8"),
                    "nutriscore_grade": pd.Categorical(list("aebbec"), categories=list("abcde"), ordered=True),
                    "sugars": [1.0, 3.0, 5.0, 7.0, 9.0, np.nan], "salt": [0.1, 0.3, 0.5, 0.7, 0.9, 1.1]})

# 6.1
nb = s.nova_by_group(toy)
check_eq(nb.index.tolist(), ["B", "A", "C"], "sorted by the share of NOVA 4")
check(np.allclose(nb.sum(axis=1), 1), "each row sums to 1")
check_eq(float(nb.loc["A", 4]), 0.5, "half of A is NOVA 4")
nbp = s.nova_by_group(p)
check_eq(nbp.index[0], "Sugary snacks", "the group with most NOVA 4")
check_eq(round(float(nbp.loc["Fruits and vegetables", 1]), 3), 0.656, "Fruits and vegetables: share NOVA 1")

# 6.2
gc = s.grade_counts(toy)
check_eq(gc.loc["All", "All"], 6, "the grand total")
check_eq(int(gc.loc["A", "e"]), 1, "A has one product of grade e")
check(not gc.isna().any(axis=None), "zeros, not missing values")
gcp = s.grade_counts(p)
graded = p["nutriscore_grade"].notna() & p["food_group"].notna()
check_eq(int(gcp.loc["All", "All"]), int(graded.sum()), "the total counts every graded product with a group")
check_eq(gcp.loc["Sugary snacks"].tolist(), [5, 8, 38, 147, 793, 991], "Sugary snacks by grade")

# 6.3 and 6.4
m = s.medians_long(toy, ("sugars", "salt"))
check_eq(m.index.names, ["food_group", "food_subgroup", "nutrient"], "three named levels")
check_eq(float(m.loc[("B", "b1", "sugars")]), 6.0, "a median")
check(("C", "c1", "sugars") not in m.index, "a missing median is dropped")
og = s.one_group(m, "B")
check_eq(og.columns.tolist(), ["sugars", "salt"], "nutrients as columns, in their order")
check_eq(og.index.tolist(), ["b1", "b2"], "subgroups as rows")
mp = s.medians_long(p)
check_eq(len(mp), 113, "medians of the release")
ss = s.one_group(mp, "Sugary snacks")
check_eq(ss.index.tolist(), ["Biscuits and cakes", "Chocolate products", "Pastries", "Sweets"], "its subgroups")

# 6.5 and 6.6
r = s.yearly_report(p)
t = s.tidy_report(r)
check_eq(list(t.columns), ["food_group", "year", "measure", "value"], "tidy columns")
check_eq(str(t["year"].dtype)[:3], "int", "the year is a number")
check_eq(len(t), int(r.drop(columns="food_group").notna().sum().sum()), "one row per value of the report")
check_eq(t.iloc[0].tolist(), ["Baby foods and milks", 2023, "n", 3.0], "the first row")
again = s.report_again(t)
check_eq(again.columns.nlevels, 2, "two levels of columns")
check_eq(float(again.loc["Beverages", (2024, "n")]), 176.0, "beverages added in 2024")
check(np.allclose(again[(2025, "sugars")].to_numpy(), r.set_index("food_group")["2025 sugars"].to_numpy(),
                  equal_nan=True), "the round trip keeps the values")
report("test_shapes")
