"""Tests of filters.py (Session 25). Run: make test (or python3 test_filters.py)."""
import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import filters as F  # noqa: E402

p = labdata.load_release()

# 25.1
q = F.filter_products(p, ["Sugary snacks"])
check(len(q) > 0 and (q["food_group"] == "Sugary snacks").all(), "one group")
check_eq(len(q), int(((p["food_group"] == "Sugary snacks") & p["nutriscore_grade"].notna()).sum()),
         "every graded product of the group")
q2 = F.filter_products(p, ["Sugary snacks", "Beverages"], "b")
check(q2["nutriscore_grade"].isin(["a", "b"]).all() and len(q2) > 0, "grades a and b only")
q3 = F.filter_products(p, ["Sugary snacks"], "e", "PARLE-G")
check(len(q3) > 0 and q3["product_name"].str.lower().str.contains("parle-g", regex=False).all(), "any case")
check_eq(len(F.filter_products(p, ["Beverages"], "e", "(")), int(
    ((p["food_group"] == "Beverages") & p["nutriscore_grade"].notna()
     & p["product_name"].str.contains("(", regex=False, na=False)).sum()), "text is not a pattern")
check_eq(len(F.filter_products(p, [])), 0, "no groups, no rows")
check(q.index.isin(p.index).all() and not q.index.equals(pd.RangeIndex(len(q))), "the index is kept")

# 25.2
k = F.key_numbers(q, p)
check_eq(sorted(k), ["median_kcal", "nova4", "products", "share"], "keys")
check_eq(k["products"], len(q), "count")
check(abs(k["share"] - len(q) / len(p)) < 1e-12, "share")
check_eq(k["median_kcal"], float(q["energy_kcal"].median()), "median energy")
check(0.8 < k["nova4"] < 1.0, "most sugary snacks are NOVA 4")
e = F.key_numbers(p.iloc[:0], p)
check_eq((e["products"], e["median_kcal"], e["nova4"]), (0, None, None), "an empty selection")

# 25.3
b = F.csv_bytes(q3, ["code", "product_name"])
check(isinstance(b, bytes), "bytes")
back = pd.read_csv(io.BytesIO(b), dtype={"code": str})
check_eq(list(back.columns), ["code", "product_name"], "the columns, no index")
check_eq(back["code"].tolist(), q3["code"].tolist(), "the codes survive, leading zeros too")

report("test_filters")
