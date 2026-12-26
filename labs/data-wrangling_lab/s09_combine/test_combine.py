"""Tests of combine.py (Session 9). Run: make test (or python3 test_combine.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import combine as C  # noqa: E402

p = labdata.load_release()

# 9.1
w = C.world_products()
check_eq(w.shape, (14569, 34), "the world sample, prepared")
check_eq(list(w.columns), list(p.columns), "the same columns as Release 1")

# 9.2
both = C.stack_markets(p, w)
check_eq(both.shape, (25169, 35), "both tables")
check_eq(both.columns[0], "market", "market first")
check_eq(both["market"].value_counts().to_dict(), {"world": 14569, "India": 10600}, "rows of each market")
check_eq(list(both.index[:2]), [0, 1], "a new index")
check(all(isinstance(both[c].dtype, pd.CategoricalDtype) for c in C.CATEGORIES), "categories kept")
check(both["nutriscore_grade"].cat.ordered and list(both["nutriscore_grade"].cat.categories) == list("abcde"),
      "grades ordered a to e")
check_eq(len(both["food_subgroup"].cat.categories), 40, "subgroups of both markets")

# 9.3
a = pd.DataFrame({"k": [1, 2, 3], "x": list("abc")})
b = pd.DataFrame({"k": [2, 3, 3, 4], "y": list("pqrs")})
check_eq(C.join_counts(a, b, "k"), {"inner": 3, "left": 4, "right": 4, "outer": 5, "left_only": 1, "right_only": 1},
         "the joins of a small example")
ing = labdata.load_release("ingredients")[["code"]].drop_duplicates()
jc = C.join_counts(p[["code"]], ing, "code")
check_eq((jc["inner"], jc["left_only"], jc["right_only"]), (6400, 4200, 0), "products with and without ingredients")

# 9.4
sb = C.shared_brands(p, w)
check_eq(len(sb), 193, "brands on both sides")
check_eq(sb.iloc[0].tolist(), ["nestle", 96, 62], "the brand with most products in all")

# 9.5
ta = pd.DataFrame({"k": ["x", "x", None, "y"]})
tb = pd.DataFrame({"k": ["x", "x", "x", None, None, "z"]})
check_eq(C.blowup(ta, tb, "k"), (4, 6, 8, 8), "2 x 3 for x, and 1 x 2 for the missing keys")
r = C.blowup(p[["brand_key"]], w[["brand_key"]], "brand_key")
check_eq(r[2], r[3], "the join's rows, as predicted")
check_eq(r[2], 3479468, "rows of the join of the two markets on brand_key")

# 9.6
cm = C.compare_markets(both, "sugars", 30)
check_eq(list(cm.columns), ["India", "world", "difference"], "the columns")
check(cm["difference"].is_monotonic_increasing, "sorted by difference")
check_eq(len(cm), 24, "subgroups with 30 values in each market")
check_eq(cm.index[-1], "Fruits", "the largest difference")
check(np.allclose(cm["difference"], cm["India"] - cm["world"]), "difference = India - world")
report("test_combine")
