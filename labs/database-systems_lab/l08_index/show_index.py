"""show_index.py (Lab 8): the B+ tree on a million prices, PostgreSQL's indexes on the same column, and the point
where an index stops paying: index scan, bitmap scan and sequential scan timed over growing shares of the table."""
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import labplot  # noqa: E402
import index  # noqa: E402
from bptree import BPlusTree  # noqa: E402

conn = labdb.connect()
index.prepare(conn)
pairs = labdb.rows(conn, "SELECT price_paise, sale_id FROM l08.sale")
conn.rollback()
print("l08.sale: %d rows" % len(pairs))
random.Random(402).shuffle(pairs)
part = pairs[:200000]
t0 = time.perf_counter()
t = BPlusTree(100)
for k, v in part:
    t.insert(k, v)
dt = time.perf_counter() - t0
s = t.stats()
print("B+ tree, order 100, 200000 inserts in random order: %.1f s; height %d, %d leaves, leaves %.0f%% full"
      % (dt, s["height"], s["leaves"], 100 * s["fill"]))
t0 = time.perf_counter()
b = BPlusTree.bulk_load(sorted(part), 100, 0.9)
dt = time.perf_counter() - t0
s = b.stats()
print("B+ tree, order 100, bulk loaded from the same pairs sorted: %.2f s; height %d, %d leaves, %.0f%% full"
      % (dt, s["height"], s["leaves"], 100 * s["fill"]))
b = BPlusTree.bulk_load(sorted(pairs), 100, 0.9)
s = b.stats()
print("B+ tree, order 100, bulk loaded with all %d pairs: height %d, %d nodes, %d distinct keys"
      % (len(pairs), s["height"], s["nodes"], s["keys"]))
print()
print("%-16s %6s %9s %7s %9s" % ("index", "levels", "MB", "leaves", "density"))
for name in ("sale_pkey", "sale_price", "sale_day", "sale_store_day"):
    r = labdb.rows(conn, "SELECT tree_level, index_size, leaf_pages, avg_leaf_density FROM pgstatindex(%s)",
                   ("l08." + name,))[0]
    print("%-16s %6d %9.1f %7d %8.1f%%" % (name, r[0] + 1, r[1] / 2 ** 20, r[2], r[3]))
size = labdb.scalar(conn, "SELECT pg_relation_size('l08.sale_day_brin')")
print("%-16s %6s %9.3f   (%d pages of 8192 bytes)" % ("sale_day_brin", "-", size / 2 ** 20, size // 8192))
conn.rollback()

# where an index stops paying
WAYS = [("sequential scan", ("enable_indexscan = off", "enable_bitmapscan = off", "enable_indexonlyscan = off")),
        ("index scan", ("enable_seqscan = off", "enable_bitmapscan = off")),
        ("bitmap scan", ("enable_seqscan = off", "enable_indexscan = off"))]
FRACS = [0.0001, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 0.6]
N = len(pairs)
prices = sorted(k for k, _ in pairs)
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
for ax, (col, title) in zip(axes, [("sale_id", "sale_id: the rows are stored in its order"),
                                   ("price_paise", "price_paise: in no order on the pages")]):
    print()
    print("WHERE %s < x: milliseconds (one worker), and what the planner chooses" % col)
    print("%8s %10s %10s %10s   %s" % ("share", "sequential", "index", "bitmap", "chosen"))
    res = {w: [] for w, _ in WAYS}
    for f in FRACS:
        x = int(f * N) + 1 if col == "sale_id" else prices[int(f * N)]
        sql = "SELECT sum(qty) FROM l08.sale WHERE %s < %d" % (col, x)
        for w, sets in WAYS:
            res[w].append(index.timed(conn, sql, ("max_parallel_workers_per_gather = 0",) + sets))
        with conn.cursor() as cur:
            cur.execute("SET LOCAL max_parallel_workers_per_gather = 0")
        chosen = [n for n, _ in index.plan_nodes(conn, sql) if "Scan" in n and "Heap" not in n]
        print("%7.2f%% %10.1f %10.1f %10.1f   %s" % (100 * f, res["sequential scan"][-1], res["index scan"][-1],
                                                   res["bitmap scan"][-1], ", ".join(chosen)))
    for k, (w, _) in enumerate(WAYS):
        ax.plot([100 * f for f in FRACS], res[w], marker="o", ms=3, label=w, color=labplot.PALETTE[k],
                ls=["-", "--", ":"][k])
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("share of the table selected (%)")
    ax.set_title(title, fontsize=9)
axes[0].set_ylabel("milliseconds")
axes[0].legend()
print("saved", labplot.save(fig, "lab08_crossover"))

# BRIN against B-tree on day, for one week; DROP INDEX inside a transaction, then ROLLBACK: the index is back
sql = "SELECT sum(qty) FROM l08.sale WHERE day BETWEEN '2025-06-01' AND '2025-06-07'"
with_both = index.timed(conn, sql, ("max_parallel_workers_per_gather = 0",))
with conn.cursor() as cur:
    cur.execute("DROP INDEX l08.sale_day")
    cur.execute("SET LOCAL max_parallel_workers_per_gather = 0")
    cur.execute("EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) " + sql)
    brin = cur.fetchone()[0][0]["Execution Time"]
conn.rollback()
print()
print("one week of sales: %.1f ms with the B-tree on day, %.1f ms with only the BRIN index (dropped and rolled back:"
      " sale_day still exists: %s)" % (with_both, brin, labdb.scalar(conn, "SELECT to_regclass('l08.sale_day') IS "
                                                                           "NOT NULL")))
