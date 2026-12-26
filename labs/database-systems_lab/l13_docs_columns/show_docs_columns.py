"""show_docs_columns.py (Lab 13): one document, what documents and their GIN index cost and save, the star schema
in Parquet column by column, and the same star query timed on PostgreSQL and on DuckDB."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import labplot  # noqa: E402
import docs  # noqa: E402
import star  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

conn = labdb.connect()
docs.build(conn)
d = labdb.scalar(conn, "SELECT doc FROM l13.doc WHERE jsonb_array_length(doc->'additives') = 3 AND "
                       "jsonb_array_length(doc->'labels') >= 2 AND jsonb_array_length(doc->'ingredients') "
                       "BETWEEN 4 AND 6 ORDER BY code LIMIT 1")
print("one document:")
print(json.dumps(d, indent=2, ensure_ascii=False))
size = dict(labdb.rows(conn, "SELECT c.relname, pg_total_relation_size(c.oid) FROM pg_class c JOIN pg_namespace n "
                             "ON n.oid = c.relnamespace WHERE (n.nspname, c.relname) IN (('l13', 'doc'), "
                             "('l13', 'doc_gin'), ('food', 'product'), ('food', 'product_additive'), ('food', "
                             "'additive'), ('food', 'product_label'), ('food', 'ingredient'), ('food', 'brand'))"))
conn.rollback()
tables = sum(v for k, v in size.items() if k not in ("doc", "doc_gin"))
print("l13.doc with its GIN index: %.1f MB (the GIN index alone %.1f MB); the six tables it came from, with their"
      " indexes: %.1f MB" % (size["doc"] / 2 ** 20, size["doc_gin"] / 2 ** 20, tables / 2 ** 20))
sql = labdb.read("vegetarian.sql")
sql = "\n".join(l for l in sql.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")


def best(sql, sets=()):
    out = []
    for _ in range(5):
        with conn.cursor() as cur:
            for s in sets:
                cur.execute("SET LOCAL " + s)
            cur.execute("EXPLAIN (ANALYZE, FORMAT JSON) " + sql)
            j = cur.fetchone()[0][0]
        conn.rollback()
        out.append(j["Execution Time"])
    return min(out), j["Plan"]


t_seq, p1 = best(sql, ("enable_bitmapscan = off",))
t_gin, p2 = best(sql, ("enable_seqscan = off",))
t_any, p3 = best(sql)
print("vegetarian.sql: %.1f ms reading every document, %.1f ms through the GIN index; the planner chose %s (%.1f ms)"
      % (t_seq, t_gin, "the index" if "doc_gin" in json.dumps(p3) else "to read every document", t_any))

# the star in Parquet
print()
folder = os.path.join("out", "star")
files = star.export(conn, folder)
pg = labdb.scalar(conn, "SELECT pg_relation_size('shop.sale')")
conn.rollback()
csv = os.path.join(folder, "sale.csv")
labdb.df(conn, "SELECT * FROM shop.sale ORDER BY sale_id").to_csv(csv, index=False)
conn.rollback()
print("the sales: %.1f MB as a PostgreSQL table, %.1f MB as CSV, %.1f MB as Parquet (zstd)"
      % (pg / 2 ** 20, os.path.getsize(csv) / 2 ** 20, files["sale"] / 2 ** 20))
os.remove(csv)
meta = pq.ParquetFile(os.path.join(folder, "sale.parquet")).metadata
t = pq.read_table(os.path.join(folder, "sale.parquet"))
WIDTH = {"sale_id": 8, "day": 4, "store_id": 4, "code": 14, "qty": 2, "price_paise": 4}
print("%-12s %10s %12s %10s %12s %9s" % ("column", "plain", "dictionary", "runs", "Parquet", "distinct"))
rows = []
for i, col in enumerate(t.column_names):
    vals = t.column(col).to_pylist()
    z = star.sizes(vals, WIDTH[col])
    parquet = sum(meta.row_group(g).column(i).total_compressed_size for g in range(meta.num_row_groups))
    rows.append((col, z, parquet))
    print("%-12s %10d %12d %10d %12d %9d" % (col, z["plain"], z["dictionary"], z["runs"], parquet, len(set(vals))))
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
fig, ax = plt.subplots(figsize=(8, 3.6))
x = np.arange(len(rows))
for k, (name, f) in enumerate((("plain", lambda r: r[1]["plain"]), ("dictionary", lambda r: r[1]["dictionary"]),
                               ("runs", lambda r: r[1]["runs"]), ("Parquet (zstd)", lambda r: r[2]))):
    ax.bar(x + (k - 1.5) * 0.2, [f(r) / 2 ** 20 for r in rows], 0.2, label=name, color=labplot.PALETTE[k])
ax.set_xticks(x)
ax.set_xticklabels([r[0] for r in rows])
ax.set_ylabel("MB")
ax.set_title("One column at a time: a million sales")
ax.legend(fontsize=8)
ax.grid(axis="x", visible=False)
print("saved", labplot.save(fig, "lab13_columns"))

# the same SQL on two engines
print()
con = star.duck(folder)
olap = labdb.read("olap.sql")
olap = "\n".join(l for l in olap.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")
t_pg, _ = best(olap)
t1, t0 = [], 0
for _ in range(5):
    t0 = time.perf_counter()
    con.execute(olap).fetchall()
    t1.append((time.perf_counter() - t0) * 1000)
print("olap.sql: PostgreSQL %.0f ms on its tables; DuckDB %.0f ms on the Parquet files (best of 5)"
      % (t_pg, min(t1)))


def duck_ms(sql):
    ts = []
    for _ in range(5):
        t0 = time.perf_counter()
        con.execute(sql).fetchall()
        ts.append((time.perf_counter() - t0) * 1000)
    return min(ts)


one = duck_ms("SELECT sum(qty) FROM shop.sale")
six = duck_ms("SELECT sum(qty), max(sale_id), min(day), max(store_id), max(code), max(price_paise) FROM shop.sale")
print("DuckDB: a sum over one column of the million sales %.1f ms; one aggregate over each of the six columns %.1f ms"
      % (one, six))
