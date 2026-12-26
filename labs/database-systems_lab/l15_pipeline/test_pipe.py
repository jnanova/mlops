"""Tests of Lab 15: features.sql, pipe.py, judge.sql and drift.sql. Run: make test."""
import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pipe  # noqa: E402

conn = labdb.connect()
pipe.prepare(conn)
# 15.1
labdb.done("features.sql", "15.1")
f = labdb.df(conn, "SELECT * FROM l15.features ORDER BY code")
p = labdb.df(conn, "SELECT code, created, nova_group, brand_key, product_name FROM food.product WHERE nova_group "
                   "IS NOT NULL ORDER BY code")
na = labdb.df(conn, "SELECT code, count(*) AS n FROM food.product_additive GROUP BY code")
ni = labdb.df(conn, "SELECT code, count(*) AS n FROM food.ingredient GROUP BY code")
conn.rollback()
check_eq(list(f.columns), ["code", "created", "energy_kcal", "fat", "carbohydrates", "sugars", "protein", "salt",
                           "additives", "ingredients", "y"], "the columns of the view")
check_eq(len(f), len(p), "one row per product with a NOVA group (%d)" % len(p))
check_eq(list(f.y), [int(g == 4) for g in p.nova_group], "y = 1 for NOVA 4")
check_eq(list(f.additives), [int(x) for x in f[["code"]].merge(na, how="left").n.fillna(0)], "additives counted")
check_eq(list(f.ingredients), [int(x) for x in f[["code"]].merge(ni, how="left").n.fillna(0)], "ingredients counted")
# 15.2
labdb.done("features.sql", "15.2")
hs = dict(labdb.rows(conn, "SELECT code, part FROM l15.hash_split"))
conn.rollback()


def gkey(r):
    return ("" if pd.isna(r.brand_key) else r.brand_key) + "|" + (r.code if pd.isna(r.product_name)
                                                                   else r.product_name).lower()


def part_of(r):
    key = gkey(r)
    return "test" if hashlib.md5(key.encode()).digest()[0] < 51 else "train"


want = {r.code: part_of(r) for r in p.itertuples()}
check_eq(hs, want, "the hash split, as Python's hashlib computes it")
share = sum(v == "test" for v in hs.values()) / len(hs)
check(0.17 < share < 0.23, "about 20%% test (%.3f)" % share)
p["key"] = [gkey(r) for r in p.itertuples()]
check(p.assign(part=p.code.map(hs)).groupby("key").part.nunique().max() == 1, "a group key never on both sides")
# 15.3
labdb.done("features.sql", "15.3")
ts = dict(labdb.rows(conn, "SELECT code, part FROM l15.time_split"))
conn.rollback()
cut = f.created.sort_values().iloc[int(np.ceil(0.8 * len(f))) - 1]
check_eq(ts, {r.code: "test" if r.created > cut else "train" for r in f.itertuples()}, "the time split at %s" % cut)
# 15.4
content = pipe.snapshot(conn, "v1")
rows = [r[0] for r in labdb.rows(conn, "SELECT t::text FROM l15.snap_v1 t ORDER BY code")]
log = labdb.rows(conn, "SELECT name, rows, content FROM l15.snapshot_log")
conn.rollback()
check_eq(content, hashlib.md5("\n".join(rows).encode()).hexdigest(), "the content hash")
check_eq([tuple(r) for r in log], [("v1", len(f), content)], "recorded in snapshot_log")
check_eq(pipe.snapshot(conn, "v1_again"), content, "the same data: the same hash")
with conn.cursor() as cur:
    cur.execute("CREATE TABLE l15.tmp AS SELECT * FROM l15.snap_v1")
    cur.execute("UPDATE l15.tmp SET sugars = sugars + 0.1 WHERE code = (SELECT min(code) FROM l15.tmp)")
    cur.execute("SELECT md5(string_agg(t::text, E'\\n' ORDER BY t.code)) FROM l15.tmp t")
    changed = cur.fetchone()[0]
conn.rollback()
check(changed != content, "one value changed: another hash")
# 15.5
tr = pipe.load(conn, "v1", "hash", "train")
te = pipe.load(conn, "v1", "hash", "test")
check_eq((len(tr), len(te)), (sum(v == "train" for v in hs.values()), sum(v == "test" for v in hs.values())),
         "load: the two parts")
check_eq(list(te.code), sorted(c for c, v in hs.items() if v == "test"), "the test codes, in order")
check_eq(len(pipe.load(conn, "v1", "time", "test")), sum(v == "test" for v in ts.values()), "the time split too")
# 15.6
m = pipe.fit(tr)
ver = pipe.version(m, content, "hash train")
pr = pipe.predict(m, te)
pipe.store_predictions(conn, ver, list(te.code), pr)
pipe.store_predictions(conn, ver, list(te.code), pr)
got = labdb.rows(conn, "SELECT count(*), count(DISTINCT model_version) FROM l15.prediction")[0]
conn.rollback()
check_eq(tuple(got), (len(te), 1), "stored once, even when scored twice")
pipe.store_predictions(conn, "baseline", list(te.code), np.full(len(te), tr.y.mean()))
# 15.7
got, cols = labdb.query_file(conn, "judge.sql")
check_eq(cols, ["model_version", "n", "accuracy", "brier"], "the columns")
yt = te.y.to_numpy()


def r4(x):
    from decimal import Decimal, ROUND_HALF_UP
    return Decimal(repr(float(x))).quantize(Decimal("0.0001"), ROUND_HALF_UP)


want = sorted([("baseline", len(te), r4(np.mean((tr.y.mean() >= 0.5) == yt)), r4(np.mean((tr.y.mean() - yt) ** 2))),
               (ver, len(te), r4(np.mean((pr >= 0.5) == yt)), r4(np.mean((pr - yt) ** 2)))])
check_eq([r[:2] for r in got], [w[:2] for w in want], "two models, each on the test part")
check(all(abs(float(a[2]) - float(b[2])) <= 1e-4 and abs(float(a[3]) - float(b[3])) <= 1e-4
          for a, b in zip(got, want)), "accuracy and Brier score as NumPy computes them: %s" % got)
# 15.8
got, cols = labdb.query_file(conn, "drift.sql")
d = f.merge(p[["code"]].assign(part=p.code.map(ts)))
d = d[d.sugars.notna()]
trs, tes = d[d.part == "train"].sugars.to_numpy(), d[d.part == "test"].sugars.to_numpy()
edges = np.percentile(trs, [10, 20, 30, 40, 50, 60, 70, 80, 90], method="inverted_cdf")
bt = np.searchsorted(edges, trs, side="right")
bq = np.searchsorted(edges, tes, side="right")
psi = 0.0
for b in sorted(set(bt) | set(bq)):
    pp = max(np.mean(bt == b), 1e-4)
    qq = max(np.mean(bq == b), 1e-4)
    psi += (qq - pp) * np.log(qq / pp)
check_eq(cols, ["psi"], "one column")
check(abs(float(got[0][0]) - psi) < 1e-4, "PSI of sugars: %s (NumPy: %.4f)" % (got[0][0], psi))
conn.rollback()
report("test_pipe")
