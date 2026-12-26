"""Tests of the ten queries of Lab 3. Run: make test (or python3 test_queries.py).

Each answer is computed a second way, with pandas from the data files of the release (never with SQL), and the two
must agree. The test stops at the first query that is still marked TODO.
"""
import os
import sys
from decimal import ROUND_HALF_UP, Decimal

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402

D = "../data/"
p = pd.read_csv(D + "products_r1.csv.gz", dtype={"code": str})
lab = pd.read_csv(D + "labels_r2.csv.gz", dtype={"code": str})
add = pd.read_csv(D + "additives_r2.csv.gz", dtype={"code": str})
# the brand name of food.brand: the spelling written most often for the key, ties by the spelling
sp = p.dropna(subset=["brand_key"]).groupby(["brand_key", "brand"]).size().reset_index(name="n")
sp = sp.sort_values(["brand_key", "n", "brand"], ascending=[True, False, True]).drop_duplicates("brand_key")
brand_name = dict(zip(sp["brand_key"], sp["brand"]))


def r3(num, den):
    return Decimal(num) / Decimal(den)


def q(c, d=3):
    return c.quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


conn = labdb.connect()


def run(f, step, cols):
    rows, got = labdb.query_file(conn, f, step)
    check_eq(got, cols, "the columns of " + f)
    return rows


# 3.1
rows = run("q01_groups.sql", "3.1", ["food_group", "products", "nova4_share"])
g = p.dropna(subset=["food_group"])
want = []
for name, d in g.groupby("food_group"):
    nv = d["nova_group"].dropna()
    want.append((name, len(d), q(r3(int((nv == 4).sum()), len(nv))) if len(nv) else None))
want.sort(key=lambda t: (-t[1], t[0]))
check_eq(rows, want, "groups, sizes and shares of NOVA 4")

# 3.2
rows = run("q02_brands.sql", "3.2", ["brand_name", "products"])
c = p.dropna(subset=["brand_key"]).groupby("brand_key").size()
want = sorted(((brand_name[k], n) for k, n in c.items()), key=lambda t: (-t[1], t[0]))[:10]
check_eq(rows, want, "the ten largest brands")

# 3.3
rows = run("q03_classes.sql", "3.3", ["additive_class", "products"])
a = add.assign(additive_class=add["additive_class"].fillna("unknown"))
c = a.groupby("additive_class")["code"].nunique()
check_eq(rows, sorted(c.items(), key=lambda t: (-t[1], t[0])), "products per class of additive")

# 3.4
rows = run("q04_labels.sql", "3.4", ["nova_group", "products", "with_label"])
has = p["code"].isin(set(lab["code"]))
want = []
for k in [1, 2, 3, 4, None]:
    m = p["nova_group"].isna() if k is None else p["nova_group"] == k
    want.append((k, int(m.sum()), int((m & has).sum())))
check_eq(rows, want, "products and products with a label, per NOVA group")
check_eq(sum(r[1] for r in rows), 10600, "every product counted once")

# 3.5
rows = run("q05_unknown.sql", "3.5", ["above", "not_above", "unknown", "total"])
s = p["sugars"]
check_eq(rows, [(int((s > 10).sum()), int((s <= 10).sum()), int(s.isna().sum()), len(p))], "three counts")
check_eq(rows[0][0] + rows[0][1] + rows[0][2], rows[0][3], "TRUE + FALSE + UNKNOWN = all")

# 3.6
rows = run("q06_not_in.sql", "3.6", ["not_in", "not_exists"])
nova1 = set(p.loc[p["nova_group"] == 1, "brand_key"].dropna())
want = int((p["brand_key"].notna() & ~p["brand_key"].isin(nova1)).sum())
check(p.loc[p["nova_group"] == 1, "brand_key"].isna().any(), "(some NOVA 1 products have no brand)")
check_eq(rows, [(0, want)], "NOT IN finds nothing; NOT EXISTS finds the products")

# 3.7
rows = run("q07_sweet.sql", "3.7", ["code", "food_subgroup", "sugars"])
avg = p.groupby("food_subgroup")["sugars"].mean()
m = p["food_subgroup"].notna() & (p["sugars"] > 2 * p["food_subgroup"].map(avg))
want = p[m].sort_values("code")
check_eq([r[0] for r in rows], list(want["code"]), "the products more than twice as sweet as their subgroup")
check(all(r[1] == s and r[2] == v for r, s, v in zip(rows, want["food_subgroup"], want["sugars"])),
      "with their subgroups and sugars")

# 3.8
rows = run("q08_pairs.sql", "3.8", ["label_a", "label_b", "products"])
pairs = lab.merge(lab, on="code")
pairs = pairs[pairs["label_x"] < pairs["label_y"]].groupby(["label_x", "label_y"]).size()
want = sorted(((a, b, n) for (a, b), n in pairs.items()), key=lambda t: (-t[2], t[0], t[1]))[:10]
check_eq(rows, want, "the pairs of labels found together most often")

# 3.9
rows = run("q09_having.sql", "3.9", ["brand_name", "products", "nova4_share"])
d = p.dropna(subset=["brand_key", "nova_group"])
want = []
for k, x in d.groupby("brand_key"):
    n4 = int((x["nova_group"] == 4).sum())
    if len(x) >= 20 and 2 * n4 > len(x):
        want.append((brand_name[k], len(x), q(r3(n4, len(x)))))
want.sort(key=lambda t: (-t[2], t[0]))
check_eq(rows, want, "the brands with mostly ultra-processed products")

# 3.10
rows = run("q10_sets.sql", "3.10", ["in_both", "only_nova4", "in_either"])
j = add.merge(p[["code", "nova_group"]], on="code")
t4 = set(j.loc[j["nova_group"] == 4, "tag"])
t13 = set(j.loc[j["nova_group"].between(1, 3), "tag"])
check_eq(rows, [(len(t4 & t13), len(t4 - t13), len(t4 | t13))], "intersection, difference and union")
report("test_queries")
