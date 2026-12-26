"""show_ops.py (Lab 9): pages read and written by the three joins as memory grows, the passes of the external
sort, and the same decisions inside PostgreSQL: the plan of revenue.sql, each join method forced in turn, and what
work_mem does to a sort and to a hash join."""
import math
import os
import sys
import time
from operator import itemgetter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import labplot  # noqa: E402
import ops  # noqa: E402
import plans  # noqa: E402

conn = labdb.connect()
R = [tuple(r) for r in labdb.rows(conn, "SELECT code, food_group FROM food.product ORDER BY random()")]
S = [tuple(r) for r in labdb.rows(conn, "SELECT code, qty FROM shop.sale WHERE sale_id % 25 = 0 ORDER BY sale_id")]
conn.rollback()
k0 = itemgetter(0)
d = ops.Disk(40)
d.store("R", R)
d.store("S", S)
NR, NS = d.pages("R"), d.pages("S")
print("R: %d products in %d pages; S: %d sales in %d pages (40 rows a page)" % (len(R), NR, len(S), NS))
print()
print("the external sort of S")
print("%6s %7s %7s %8s" % ("M", "runs", "passes", "I/O"))
for M in (3, 5, 10, 40, 1001):
    d.reads = d.writes = 0
    out, passes = ops.external_sort(d, "S", k0, M)
    d.drop(out)
    print("%6d %7d %7d %8d" % (M, math.ceil(NS / M), passes, d.io))
print()
print("the joins: pages read and written (the output is not written)")
print("%5s %12s %12s %12s   %s" % ("M", "nested loop", "sort-merge", "Grace hash", "largest partition of R"))
Ms = [4, 8, 16, 32, 64, 128, 300]
res = {"block nested loops": [], "sort-merge": [], "Grace hash": []}
fits = []
for M in Ms:
    row = []
    for name, f in (("block nested loops", ops.block_nested_loop), ("sort-merge", ops.sort_merge_join),
                    ("Grace hash", ops.grace_hash_join)):
        d.reads = d.writes = 0
        t0 = time.perf_counter()
        n = len(f(d, "R", "S", k0, k0, M))
        res[name].append(d.io)
        row.append(d.io)
    big = max(math.ceil(sum(ops.bucket(r[0], M - 1) == i for r in R) / 40) for i in range(M - 1))
    fits.append(big <= M - 2)
    print("%5d %12d %12d %12d   %d pages%s" % (M, row[0], row[1], row[2], big,
                                               "" if big <= M - 2 else ": too big for M - 2, partition again"))
print("every join returned %d rows; the least possible I/O is N_R + N_S = %d" % (n, NR + NS))
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, ax = plt.subplots(figsize=(7, 3.8))
for k, (name, v) in enumerate(res.items()):
    ax.plot(Ms, v, marker="o", ms=3, label=name, color=labplot.PALETTE[k], ls=["-", "--", ":"][k])
bad = [(m, v) for m, v, f in zip(Ms, res["Grace hash"], fits) if not f]
ax.scatter([m for m, _ in bad], [v for _, v in bad], s=60, facecolors="none", edgecolors=labplot.PALETTE[3],
           zorder=3, label="a partition of R too big for memory")
ax.axhline(NR + NS, color="grey", lw=0.8)
ax.text(Ms[-1], NR + NS, "  read each once", va="bottom", ha="right", fontsize=8, color="grey")
ax.set_xscale("log", base=2)
ax.set_yscale("log")
ax.set_xlabel("M, pages of memory")
ax.set_ylabel("pages read and written")
ax.set_title("Joining %d pages of products with %d pages of sales" % (NR, NS))
ax.legend()
print("saved", labplot.save(fig, "lab09_io"))

# PostgreSQL
print()
sql = labdb.read("revenue.sql")
sql = "\n".join(l for l in sql.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")
plan = plans.explain(conn, sql, ("max_parallel_workers_per_gather = 0",))


def show(n, depth=0):
    extra = (" (%s)" % n["Join Type"] if "Join Type" in n else "") + \
        (" (%s)" % n["Strategy"] if n.get("Strategy") not in (None, "Plain") else "") + \
        (" on " + n["Relation Name"] if "Relation Name" in n else "")
    print("%s%s%s: %d rows, %.1f ms" % ("  " * depth, n["Node Type"], extra, n["Actual Rows"],
                                       n["Actual Total Time"]))
    for c in n.get("Plans", []):
        show(c, depth + 1)


print("the plan of revenue.sql (one worker), %.0f ms:" % plan["Execution Time"])
show(plan)
print()
J = "SELECT count(*) FROM shop.sale s JOIN food.product p ON p.code = s.code WHERE p.food_group = 'Beverages'"
print("one join, each method forced (one worker): %s" % J)
for name, sets in (("hash join", ()), ("merge join", ("enable_hashjoin = off", "enable_nestloop = off")),
                   ("nested loop", ("enable_hashjoin = off", "enable_mergejoin = off"))):
    best = min(plans.explain(conn, J, ("max_parallel_workers_per_gather = 0",) + sets)["Execution Time"]
               for _ in range(3))
    top = [n["Node Type"] for n in plans.nodes(plans.explain(conn, J, ("max_parallel_workers_per_gather = 0",)
                                                             + sets)) if "Join" in n["Node Type"] or
           n["Node Type"] == "Nested Loop"]
    print("  %-12s %8.1f ms   (%s)" % (name, best, top[0]))
print()
SORT = "SELECT * FROM shop.sale ORDER BY price_paise, sale_id"
print("sorting a million sales (%s)" % SORT)
for wm in ("64kB", "1MB", "4MB", "64MB", "256MB"):
    m, used, kind = plans.sort_report(conn, SORT, wm)
    print("  work_mem %-6s %-15s %8d kB on %s" % (wm, m, used, kind))
print("the hash join of sales with products")
for wm in ("64kB", "256kB", "1MB", "4MB"):
    b, mem = plans.hash_report(conn, J.replace("= 'Beverages'", "IS NOT NULL"), wm)
    print("  work_mem %-6s %3d batches, peak memory %5d kB" % (wm, b, mem))
