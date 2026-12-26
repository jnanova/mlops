"""Tests of ra.py (Lab 1). Run: make test (or python3 test_ra.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, raises, report  # noqa: E402
import labdb  # noqa: E402
import ra  # noqa: E402
from ra import Relation  # noqa: E402

P = Relation(["code", "brand", "nova"], [("1", "amul", 4), ("2", "amul", 1), ("3", "tata", None), ("4", "dabur", 4)])
L = Relation(["code", "label"], [("1", "vegetarian"), ("2", "vegetarian"), ("2", "organic"), ("4", "vegan")])

# 1.1
s = ra.select(P, lambda t: t["nova"] == 4)
check_eq(sorted(t["code"] for t in s.dicts()), ["1", "4"], "sigma nova = 4")
check_eq(s.attrs, P.attrs, "selection keeps the attributes")
check_eq(len(ra.select(P, lambda t: t["nova"] is not None and t["nova"] < 2)), 1, "a condition that handles None")

# 1.2
b = ra.project(P, ["brand"])
check_eq(len(b), 3, "pi brand: amul once, not twice")
check_eq(ra.project(P, ["nova", "code"]).attrs, ("nova", "code"), "attributes in the order asked")
raises(ValueError, ra.project, P, ["price"])

# 1.3
check_eq(ra.rename(L, {"code": "c"}).attrs, ("c", "label"), "rho")
check_eq(ra.rename(L, {"code": "c"}).rows, L.rows, "renaming changes no row")

# 1.4
x = ra.product(ra.project(P, ["brand"]), Relation(["n"], [(1,), (2,)]))
check_eq(len(x), 6, "|r x s| = |r| |s|")
raises(ValueError, ra.product, P, L)

# 1.5
j = ra.natural_join(P, L)
check_eq(j.attrs, ("code", "brand", "nova", "label"), "attributes of the join")
check_eq(len(j), 4, "product 2 matches twice, product 3 not at all")
check_eq(len(ra.natural_join(ra.project(P, ["brand"]), Relation(["n"], [(1,), (2,)]))), 6,
         "no shared attribute: the product")
check(all(t["label"] == "vegan" for t in ra.natural_join(P, ra.select(L, lambda t: t["label"] == "vegan")).dicts()),
      "join with a selection")

# 1.6
codes_p, codes_l = ra.project(P, ["code"]), ra.project(L, ["code"])
check_eq(len(ra.union(codes_p, codes_l)), 4, "union")
check_eq([t["code"] for t in ra.difference(codes_p, codes_l).dicts()], ["3"], "difference: no label")
raises(ValueError, ra.union, P, L)

# 1.7
conn = labdb.connect()
v = ra.vegan_no_additive(conn)
check_eq(v.attrs, ("code", "product_name"), "the attributes of the answer")
want = set(labdb.rows(conn, "SELECT code FROM release.labels WHERE label = 'vegan' AND code NOT IN "
                            "(SELECT code FROM release.additives)"))
check_eq({(t["code"],) for t in v.dicts()}, want, "the vegan products without additives")
check(len(v) > 100, "more than a hundred of them")
report("test_ra")
