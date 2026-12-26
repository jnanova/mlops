"""Tests of quality.py (Session 3). Run: make test (or python3 test_quality.py)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s01_reading"),
                os.path.join(HERE, "..", "s02_types")]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import convert  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import quality as q  # noqa: E402
import reading  # noqa: E402

conv = convert.convert(reading.select_columns(reading.read_raw(labdata.raw_path("india_raw.tsv.gz"))))
core = conv[conv[q.CORE].notna().all(axis=1)]

# 3.1 check digits
check_eq([q.gtin_valid(c) for c in ["8901719101038", "8901719101039", "96385074", "12345678", "036000291452",
                                    "890171910103", "8901719101038x", "", None]],
         [True, False, True, False, True, False, False, False, False], "check digits of nine barcodes")
check_eq(int(core["code"].map(q.gtin_valid).sum()), 11035, "valid barcodes among the products with core values")

# 3.2 duplicates
toy = pd.DataFrame({"product_name": ["Marie", "MARIE", "Marie", None, None],
                    "brand_key": ["britannia", "britannia", "parle", "x", "x"],
                    "quantity_value": [250.0, 250.0, 250.0, 1.0, 1.0], "quantity_unit": ["g"] * 5})
check_eq(q.duplicate_flags(toy).tolist(), [True, True, False, False, False], "duplicates of a small table")
check_eq(int(q.duplicate_flags(core).sum()), 138, "possible duplicates among the products with core values")

# 3.3 to 3.6 the rules, on a small table
t = pd.DataFrame({"energy_kcal": [100, 950, 50, 50, -1], "fat": [10, 10, 60, 1, 1],
                  "saturated_fat": [2, 2, 1, 1.4, np.nan], "trans_fat": [0, 0, 0, 0, np.nan],
                  "carbohydrates": [20, 20, 30, 10, 10], "sugars": [5, 5, 5, 10.4, 10.6],
                  "added_sugars": [np.nan, 1, 1, 1, 11.2], "fibre": [1, 1, 1, 1, 101],
                  "protein": [5, 5, 11, 1, 1], "salt": [1, 1, 1, 1, 1]})
check_eq(q.rule_range(t).tolist(), [False, False, False, False, True], "rule range")
check_eq(q.rule_parts(t).tolist(), [False, False, False, False, True], "rule parts (with the tolerance)")
check_eq(q.rule_sum(t).tolist(), [False, False, True, False, False], "rule sum")
check_eq(q.rule_energy(t).tolist(), [False, True, False, False, True], "rule energy")

# 3.7 and 3.8
flags = q.apply_rules(t)
check_eq(list(flags.columns), ["range", "parts", "sum", "energy"], "one column per rule")
rj = q.reject_table(flags, pd.Series(["c1", "c2", "c3", "c4", "c5"]))
check_eq(rj.values.tolist(), [["c2", "energy"], ["c3", "sum"], ["c5", "energy"], ["c5", "parts"], ["c5", "range"]],
         "the long table of rejects")
fa = q.apply_rules(core)
check_eq(fa.sum().to_dict(), {"range": 194, "parts": 376, "sum": 79, "energy": 19}, "rules broken in the export")
check_eq(len(core), 11196, "products with the core values (energy from kcal or kJ)")
check_eq(int(fa.any(axis=1).sum()), 596, "products that break at least one rule")

# 3.9 to 3.11 missing values
mr = q.missing_report(core, ["fat", "fibre", "sugars"])
check_eq(mr.index.tolist(), ["fibre", "sugars", "fat"], "most missing first")
check_eq(mr["missing"].tolist(), [5134, 1027, 0], "missing counts")
check_eq(round(float(mr.loc["fibre", "share"]), 4), round(5134 / 11196, 4), "the share")
mb = q.missing_by(core, "fibre", "pnns1")
check_eq(len(mb), 11, "one share per food group")
check_eq(mb.idxmin(), "Fruits and vegetables", "the group that gives fibre most often")
cm = q.co_missing(core, ["saturated_fat", "sugars", "fibre"])
check(np.allclose(np.diag(cm), core[["saturated_fat", "sugars", "fibre"]].isna().mean()), "the diagonal: each alone")
check(np.allclose(cm.values, cm.values.T), "the table is symmetric")

# the products kept
prod, rejects = q.quality(conv)
check_eq(len(prod), 10600, "products kept")
check_eq(rejects["code"].nunique(), 596, "products rejected")
check_eq(int(prod["possible_duplicate"].sum()), 132, "possible duplicates kept, flagged")
report("test_quality")
