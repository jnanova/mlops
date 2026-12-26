"""show_pipe.py (Lab 15): the pipeline end to end: features, two splits and what each guards against, a snapshot,
two models judged in SQL on the hash split and on the time split, and drift measured for every feature."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import labplot  # noqa: E402
import numpy as np  # noqa: E402
import pipe  # noqa: E402

conn = labdb.connect()
pipe.prepare(conn)
n, y = labdb.rows(conn, "SELECT count(*), avg(y) FROM l15.features")[0]
print("l15.features: %d products, %.1f%% of them NOVA 4" % (n, 100 * y))
for name in ("hash", "time"):
    r = labdb.rows(conn, "SELECT part, count(*), round(avg(f.y), 3) FROM l15.%s_split JOIN l15.features f USING "
                         "(code) GROUP BY 1 ORDER BY 1 DESC" % name)
    print("%s split: %s" % (name, "; ".join("%s %d products, NOVA 4 share %s" % tuple(x) for x in r)))
cut = labdb.scalar(conn, "SELECT max(f.created) FROM l15.time_split s JOIN l15.features f USING (code) WHERE "
                         "s.part = 'train'")
print("the time split trains on products created up to %s" % cut)
both = labdb.scalar(conn, """
    WITH k AS (SELECT p.code, coalesce(p.brand_key, '') || '|' || lower(coalesce(p.product_name, p.code)) AS key,
                      CASE WHEN get_byte(decode(md5(p.code), 'hex'), 0) < 51 THEN 'test' ELSE 'train' END AS part
               FROM food.product p WHERE p.nova_group IS NOT NULL)
    SELECT count(*) FROM (SELECT key FROM k GROUP BY key HAVING count(DISTINCT part) = 2) t""")
groups = labdb.scalar(conn, "SELECT count(DISTINCT coalesce(brand_key, '') || '|' || lower(coalesce(product_name, "
                            "code))) FROM food.product WHERE nova_group IS NOT NULL")
print("a split by hashing the barcode would put %d of the %d products-by-name on both sides (the same product in"
      " training and in testing); hashing the group key puts none" % (both, groups))
conn.rollback()

content = pipe.snapshot(conn, "v1")
print()
print("snapshot v1: content hash %s" % content)
print()
print("%-6s %-22s %6s %9s %7s" % ("split", "model", "n", "accuracy", "brier"))
results = {}
for split in ("hash", "time"):
    tr = pipe.load(conn, "v1", split, "train")
    te = pipe.load(conn, "v1", split, "test")
    m = pipe.fit(tr)
    ver = pipe.version(m, content, split + " train")
    pipe.store_predictions(conn, ver, list(te.code), pipe.predict(m, te))
    pipe.store_predictions(conn, "baseline-" + split, list(te.code), np.full(len(te), tr.y.mean()))
    mine = (ver, "baseline-" + split)
    sql = labdb.read("judge.sql")
    if split == "time":
        sql = sql.replace("l15.hash_split", "l15.time_split")
    sql = "\n".join(l for l in sql.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")
    for v, n, acc, brier in labdb.rows(conn, sql):
        if v in mine:
            print("%-6s %-22s %6d %9s %7s" % (split, v, n, acc, brier))
            results[(split, v.startswith("baseline"))] = float(brier)
    conn.rollback()
print("l15.prediction holds %d predictions of %d model versions"
      % tuple(labdb.rows(conn, "SELECT count(*), count(DISTINCT model_version) FROM l15.prediction")[0]))
conn.rollback()

# drift of every feature, with drift.sql applied to each
print()
sql = labdb.read("drift.sql")
sql = "\n".join(l for l in sql.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")
psi = {}
for feat in pipe.FEATURES + ["y"]:
    psi[feat] = float(labdb.scalar(conn, sql.replace("sugars", feat)))
    conn.rollback()
print("population stability index, train against test of the time split (0.1: watch; 0.25: act):")
print("  " + "; ".join("%s %.4f" % kv for kv in psi.items()))
share = labdb.rows(conn, "SELECT extract(year FROM created)::int, avg(y), count(*) FROM l15.features GROUP BY 1 "
                         "HAVING count(*) >= 100 ORDER BY 1")
conn.rollback()
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
axes[0].bar(list(psi), list(psi.values()), color=[labplot.PALETTE[3] if v >= 0.1 else labplot.PALETTE[0]
                                                  for v in psi.values()])
axes[0].axhline(0.1, color="grey", lw=0.8, ls="--")
axes[0].set_title("Drift: PSI of each column, past against recent", fontsize=10)
axes[0].tick_params(axis="x", labelrotation=45, labelsize=8)
axes[0].grid(axis="x", visible=False)
axes[1].plot([r[0] for r in share], [float(r[1]) for r in share], marker="o", ms=3, color=labplot.PALETTE[0])
axes[1].set_title("Share of NOVA 4 among the products added each year", fontsize=10)
axes[1].set_xlabel("year the product was added (years with 100 or more)")
print("saved", labplot.save(fig, "lab15_drift"))
