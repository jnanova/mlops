"""Tests of Lab 4. Run: make test (or python3 test_windows.py). The answers are computed again with pandas and
Python from the data files of the release."""
import os
import sys
from collections import defaultdict, deque
from decimal import ROUND_HALF_UP, Decimal

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402

D = "../data/"
p = pd.read_csv(D + "products_r1.csv.gz", dtype={"code": str}, parse_dates=["created"])
cats = pd.read_csv(D + "categories.csv.gz")
edges = pd.read_csv(D + "category_parents.csv.gz")
conn = labdb.connect()


def q(x, d):
    return Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def run(f, step, cols):
    rows, got = labdb.query_file(conn, f, step)
    check_eq(got, cols, "the columns of " + f)
    return rows


# 4.1
rows = run("w1_top3.sql", "4.1", ["food_group", "pos", "code", "product_name", "protein"])
g = p.dropna(subset=["food_group"]).sort_values(["food_group", "protein", "code"], ascending=[True, False, True])
g = g.groupby("food_group").head(3)
check_eq([(r[0], r[2]) for r in rows], list(zip(g["food_group"], g["code"])), "the three richest in protein")
check_eq([r[1] for r in rows], [1, 2, 3] * 11, "positions 1 to 3 in each of the 11 groups")

# 4.2
rows = run("w2_ranks.sql", "4.2", ["brand_name", "products", "row_number", "rank", "dense_rank"])
c = sorted(p.dropna(subset=["brand_key"]).groupby("brand_key").size().tolist(), reverse=True)
check_eq([r[2] for r in rows], list(range(1, 16)), "row_number counts 1, 2, 3, ...")
check_eq([r[3] for r in rows], [1 + sum(1 for x in c if x > n) for n in [r[1] for r in rows]], "rank skips after a tie")
check_eq([r[4] for r in rows], [1 + len({x for x in c if x > n}) for n in [r[1] for r in rows]], "dense_rank does not")
check(any(rows[i][1] == rows[i + 1][1] for i in range(14)), "(a tie among the fifteen)")

# 4.3
rows = run("w3_years.sql", "4.3", ["year", "added", "change", "running_total", "share_so_far"])
y = p["created"].dt.year.value_counts().sort_index()
want = []
run_t = 0
for i, (yr, n) in enumerate(y.items()):
    run_t += n
    want.append((int(yr), int(n), None if i == 0 else int(n - y.iloc[i - 1]), run_t,
                 (Decimal(run_t) / Decimal(len(p))).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)))
check_eq([(r[0], r[1], r[2], int(r[3]), r[4]) for r in rows], want, "added, change, running total and share")
check_eq(rows[-1][4], Decimal("1.000"), "all products by the last year")

# 4.4
rows = run("w4_percentiles.sql", "4.4", ["food_group", "products", "median", "p90"])
want = [(k, len(s), q(np.percentile(s, 50), 2), q(np.percentile(s, 90), 2))
        for k, s in p.dropna(subset=["food_group", "sugars"]).groupby("food_group")["sugars"]]
check_eq(rows, want, "medians and 90th percentiles as numpy computes them")

# 4.5, 4.6
labdb.script_until_todo(conn, "views.sql")
labdb.done("views.sql", "4.5")
s = labdb.df(conn, "SELECT * FROM l04.product_summary")
check_eq(list(s.columns), ["code", "product_name", "brand_name", "food_group", "nova_group", "additives", "labels"],
         "the columns of the view")
check_eq(len(s), 10600, "one row per product")
add = pd.read_csv(D + "additives_r2.csv.gz", dtype={"code": str}).groupby("code").size()
check_eq(int(s["additives"].sum()), int(add.sum()), "additives counted")
check_eq(int((s["additives"] == 0).sum()), 10600 - len(add), "products with none show 0")
labdb.done("views.sql", "4.6")
par = defaultdict(list)
for t, u in edges.itertuples(index=False):
    par[t].append(u)
want = {}
for t in cats["tag"]:
    dist = {t: 0}
    dq = deque([t])
    while dq:
        x = dq.popleft()
        for u in par[x]:
            if u not in dist:
                dist[u] = dist[x] + 1
                dq.append(u)
    for a, d in dist.items():
        want[(t, a)] = d
got = {(t, a): d for t, a, d in labdb.rows(conn, "SELECT tag, ancestor, depth FROM l04.category_closure")}
check_eq(len(got), len(want), "the number of (category, ancestor) pairs")
check(got == want, "every pair, at its shortest depth")

# 4.7
rows = run("w5_under.sql", "4.7", ["category", "products"])
pc = p.dropna(subset=["categories_tags"]).assign(tag=lambda d: d["categories_tags"].str.split(","))
pc = pc.explode("tag")[["code", "tag"]]
pc = pc[pc["tag"].isin(set(cats["tag"]))]
roots = set(cats["tag"]) - set(edges["tag"])
anc = defaultdict(set)
for (t, a) in want:
    if a in roots:
        anc[t].add(a)
under = defaultdict(set)
for code, t in pc.itertuples(index=False):
    for a in anc[t]:
        under[a].add(code)
w5 = sorted(((r, len(c)) for r, c in under.items()), key=lambda x: (-x[1], x[0]))[:10]
check_eq(rows, w5, "products under each top-level category")
report("test_windows")
