"""Tests of review1.py (Session 12). Run: make test (or python3 test_review1.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import review1 as R  # noqa: E402

p = labdata.load_release()
labels = labdata.load_release("labels")
adds = labdata.load_release("additives")

# 12.1
b = R.brand_report(p, "HALDIRAM'S")
check_eq(list(b.columns), ["n", "energy", "sugars"], "the columns")
check_eq(int(b["n"].sum()), 164, "all the products of Haldiram's")
check_eq(b.index[:2].tolist(), ["(no group)", "Salty snacks"], "largest first")
check(R.brand_report(p, "Haldirams")["n"].equals(b["n"]), "another spelling, the same brand")
check_eq(len(R.brand_report(p, "No Such Brand Ltd")), 0, "an unknown brand gives an empty table")

# 12.2
le = R.label_effect(p, labels, "no-added-sugar", "sugars")
check_eq(list(le.columns), ["with", "without", "difference"], "the columns")
check(le["difference"].is_monotonic_increasing, "sorted by difference")
check_eq(len(le), 11, "subgroups with five products on each side")
check_eq(le.index[0], "Chocolate products", "the largest drop")
check(np.allclose(le["difference"], le["with"] - le["without"]), "difference = with - without")

# 12.3
cs = R.additive_class_share(p, adds, "colour")
check_eq(cs.index[0], "Beverages", "the group with most colours")
check_eq(round(float(cs.iloc[0]), 3), 0.400, "its share")
check(cs.between(0, 1).all(), "shares between 0 and 1")

# 12.4
table, tidy = R.nova_medians(p, "salt")
check_eq(table.shape, (11, 4), "eleven groups, four NOVA groups")
check_eq(list(tidy.columns), ["food_group", "nova_group", "median"], "tidy columns")
check_eq(len(tidy), int(table.notna().sum().sum()), "one tidy row per value of the table")
row = tidy[(tidy["food_group"] == "Salty snacks") & (tidy["nova_group"] == 4)]
check_eq(round(float(row["median"].iloc[0]), 2), round(float(table.loc["Salty snacks", 4]), 2), "the same numbers")
report("test_review1")
