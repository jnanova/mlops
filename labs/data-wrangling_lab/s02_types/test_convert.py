"""Tests of convert.py (Session 2). Run: make test (or python3 test_convert.py)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s01_reading")]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import convert as c  # noqa: E402
import reading  # noqa: E402


def same(a, b):
    """Two lists equal, with NaN equal to NaN."""
    return len(a) == len(b) and all((x == y) or (pd.isna(x) and pd.isna(y)) for x, y in zip(a, b))


sel = reading.select_columns(reading.read_raw(labdata.raw_path("india_raw.tsv.gz")))

# 2.1 pack sizes
q = c.parse_quantity(pd.Series(["500 g", "1 Kg", "2 x 200 ml", "1,5 L", "Net Weight: 150gm", "१५g", "200",
                                "Amul", None, "4 Biscuits and 48g", "16 FL OZ (473 ml)"], index=range(10, 21)))
check_eq(list(q.columns), ["value", "unit"], "the columns")
check_eq(list(q.index), list(range(10, 21)), "the index of the input kept")
check(same(q["value"].tolist(), [500.0, 1000.0, 400.0, 1500.0, 150.0, 15.0, np.nan, np.nan, np.nan, 48.0, 473.0]),
      "the values: %s" % q["value"].tolist())
check(same(q["unit"].tolist(), ["g", "g", "ml", "ml", "g", "g", np.nan, np.nan, np.nan, "g", "ml"]),
      "the units: %s" % q["unit"].tolist())
allq = c.parse_quantity(sel["quantity"])
check_eq(allq["unit"].value_counts().to_dict(), {"g": 8621, "ml": 1872}, "units of all pack sizes")

# 2.2 serving sizes
s = c.parse_serving(pd.Series(["1 portion (27 g)", "100 ml (56 g)", "30g", "1 cup", "2 wafers (7.75 g)"]))
check(same(s["value"].tolist(), [27.0, 56.0, 30.0, np.nan, 7.75]), "serving values: %s" % s["value"].tolist())
alls = c.parse_serving(sel["serving_size"])
both = alls["value"].notna() & sel["serving_quantity"].notna()
agree = ((alls["value"] - sel["serving_quantity"]).abs() < 0.01) & both
check_eq((int(both.sum()), int(agree.sum())), (8281, 8262), "servings parsed by both us and the export, and agreeing")

# 2.3 energy
e = c.energy_kcal(pd.DataFrame({"energy_kcal_raw": [100.0, np.nan, 50.0, np.nan, 400.0],
                                "energy_kj_raw": [418.4, 418.4, np.nan, np.nan, 2000.0]}))
check(same(e["energy_kcal"].round(6).tolist(), [100.0, 100.0, 50.0, np.nan, 400.0]), "kcal from kJ where needed")
check(same(e["energy_source"].tolist(), ["kcal", "kJ", "kcal", np.nan, "kcal"]), "the sources")
check_eq(e["energy_mismatch"].tolist(), [False, False, False, False, True], "2000 kJ is not 400 kcal")
ea = c.energy_kcal(sel)
check_eq(ea["energy_source"].value_counts().to_dict(), {"kcal": 11429, "kJ": 23}, "sources in the export")
check_eq(int(ea["energy_mismatch"].sum()), 755, "products whose kJ and kcal disagree by more than 10%")

# 2.4 text
t = c.clean_text(pd.Series(["  Good   Day ", "", "   ", "ﬁne", None]))
check(same(t.tolist(), ["Good Day", np.nan, np.nan, "fine", np.nan]), "clean text: %s" % t.tolist())

# 2.5 and 2.6 brands
check(same(c.first_brand(pd.Series(["Mars, Snickers", "  Amul ", None])).tolist(), ["Mars", "Amul", np.nan]),
      "first brands")
k = c.brand_key(pd.Series(["Haldiram's", "HALDIRAMS", "Nestlé", "McVitie’s", "Get-A-Way, x", "!!!", None]))
check(same(k.tolist(), ["haldirams", "haldirams", "nestle", "mcvities", "getaway", np.nan, np.nan]),
      "brand keys: %s" % k.tolist())
check_eq(int(c.brand_key(sel["brands"]).nunique()), 4704, "different brand keys")

# 2.7 grades
g = c.grades(sel)
check(isinstance(g["nutriscore_grade"].dtype, pd.CategoricalDtype) and g["nutriscore_grade"].cat.ordered,
      "Nutri-Score is an ordered category")
check_eq(list(g["nutriscore_grade"].cat.categories), ["a", "b", "c", "d", "e"], "its categories")
check_eq(g["nutriscore_grade"].value_counts(sort=False).tolist(), [657, 500, 920, 982, 2640], "grades a to e")
check(bool((g["nutriscore_grade"].dropna() <= "c").sum() == 657 + 500 + 920), "grades compare in order")
check_eq(str(g["nova_group"].dtype), "Int8", "NOVA as a small nullable integer")
check_eq(g["nova_group"].value_counts().sort_index().tolist(), [1433, 532, 1152, 4667], "NOVA groups 1 to 4")
check_eq(int(g["pnns1"].isna().sum()), 16974 + 1137, "unknown food groups made missing")

# 2.8 times
ts = c.timestamps(sel)
check(pd.api.types.is_datetime64_any_dtype(ts["created"]), "created is a date and time")
check_eq(str(ts["created"].min()), "2012-04-07 16:48:24", "the first product added")
check_eq(int((ts["last_modified"] >= ts["created"]).sum()), len(sel), "no product changed before it was added")

# all of it
conv = c.convert(sel)
check_eq(list(conv.columns), c.COLUMNS, "the columns of convert")
check_eq(len(conv), len(sel), "one row for each product")
report("test_convert")
