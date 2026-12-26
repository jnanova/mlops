"""show_storage.py (Lab 7): a table page by page, and buffer pools. Reads a real page of PostgreSQL with page.py,
packs the rows of l07.p into a heap file, compacts a page as VACUUM does, compares the three buffer pools on three
traces, and watches PostgreSQL's own buffers during repeated scans of a large table."""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import db  # noqa: E402
import labdb  # noqa: E402
import labplot  # noqa: E402
import page  # noqa: E402
import bufpool  # noqa: E402

conn = labdb.connect()
labdb.script(conn, "setup.sql")
pages = labdb.scalar(conn, "SELECT pg_relation_size('l07.p') / 8192")
rows, _ = labdb.query_file(conn, "per_page.sql")
print("l07.p: %d rows; the file has %d pages of 8192 bytes, %d of them holding rows, %d to %d rows a page (the last"
      " page %d)" % (sum(r[1] for r in rows), pages, len(rows), min(r[1] for r in rows[:-1]),
                     max(r[1] for r in rows), rows[-1][1]))
empty = [b for b in range(pages) if page.Page(bytes(labdb.scalar(conn, "SELECT get_raw_page('l07.p', %s)",
                                                                    (b,)))).upper == 0]
conn.commit()
print("pages %d to %d are new, all zero bytes: PostgreSQL extends a table by many pages at once when it loads"
      " in bulk" % (empty[0], empty[-1]) if empty else "no empty pages")
raw = bytes(labdb.scalar(conn, "SELECT get_raw_page('l07.p', 0)"))
conn.commit()
P = page.Page(raw)
print("page 0: pd_lower %d, pd_upper %d, %d slots, %d bytes free" % (P.lower, P.upper, P.nslots(), P.free()))
for s, off, fl, n in P.items()[:3]:
    rec = P.get(s)
    print("  slot %d: offset %d, flags %d, length %d; header %s | data %s" % (s, off, fl, n, rec[:24].hex(" ", 4)[:26]
                                                                              + " ...", rec[24:].hex(" ", 4)))
    print("          the data as text: %r" % rec[24:])
used = sum(page.align(n) for _, _, _, n in P.items())
print("page 0: header 24 + line pointers %d + records %d (with padding %d) + free %d = 8192"
      % (4 * P.nslots(), sum(n for *_, n in P.items()), used - sum(n for *_, n in P.items()), P.free()))

# the same rows through our heap file
items = []
for b in range(pages):
    items += [(b, s, n) for s, _, _, n in page.Page(bytes(labdb.scalar(conn, "SELECT get_raw_page('l07.p', %s)",
                                                                         (b,)))).items()]
conn.commit()
h = page.HeapFile()
same = sum(h.insert(bytes(n)) == (b, s) for b, s, n in items)
print("heap file: %d of %d rows at the same ctid as in PostgreSQL, %d pages" % (same, len(items), len(h.pages)))

# compaction against VACUUM
with conn.cursor() as cur:
    cur.execute("DELETE FROM l07.p WHERE ctid IN ('(0,2)', '(0,5)', '(0,9)')")
conn.commit()
Q = page.Page(bytes(labdb.scalar(conn, "SELECT get_raw_page('l07.p', 0)")))
conn.commit()
for s in (2, 5, 9):
    Q.delete(s)
print("deleted slots 2, 5, 9 of page 0; compact gains %d bytes" % Q.compact())
conn.autocommit = True
conn.execute("VACUUM l07.p")
V = page.Page(bytes(labdb.scalar(conn, "SELECT get_raw_page('l07.p', 0)")))
print("after VACUUM, PostgreSQL's page 0 has the same line pointers as ours: %s (pd_upper %d and %d)"
      % (V.items() == Q.items(), V.upper, Q.upper))
conn.close()

# buffer pools
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
z = bufpool.zipf_trace(1000, 20000)
mixed, is_lookup = [], []
for k in range(10):                             # 2000 lookups, then a scan of the whole table, ten times
    mixed += z[2000 * k:2000 * (k + 1)] + list(range(1000))
    is_lookup += [True] * 2000 + [False] * 1000
traces = [("a scan of 1000 pages, 3 times", bufpool.scan_trace(1000, 3), None),
          ("20000 lookups (Zipf) on 1000 pages", z, None),
          ("the lookups, with a scan after every 2000", mixed, is_lookup)]


def hit_rate(pool, t, mask):
    hits = [pool.access(p) for p in t]
    if mask is None:
        return sum(hits) / len(t)
    return sum(h for h, m in zip(hits, mask) if m) / sum(mask)    # the hits of the lookups only


sizes = [50, 100, 200, 400, 800, 1000]
fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
print()
print("%-42s %6s %6s %6s %6s" % ("trace", "frames", "LRU", "Clock", "MRU"))
for ax, (name, t, mask) in zip(axes, traces):
    res = {}
    for k, (pname, cls) in enumerate([("LRU", bufpool.LRU), ("Clock", bufpool.Clock), ("MRU", bufpool.MRU)]):
        res[pname] = [hit_rate(cls(n), t, mask) for n in sizes]
        ax.plot(sizes, res[pname], marker="o", ms=3, label=pname, color=labplot.PALETTE[k], ls=["-", "--", ":"][k])
    for i in (1, 3):
        print("%-42s %6d %6.3f %6.3f %6.3f" % (name, sizes[i], res["LRU"][i], res["Clock"][i], res["MRU"][i]))
    ax.set_title(name, fontsize=9)
    ax.set_xlabel("frames in the pool")
axes[0].set_ylabel("hit rate")
axes[0].legend()
print("saved", labplot.save(fig, "lab07_hits"))

# PostgreSQL's own buffers: a scan of a table larger than a quarter of shared_buffers uses a small ring. The first
# read of a newly loaded table also writes to its pages (hint bits, Unit 4); with checksums on, the first such change
# after a checkpoint is written to the log, and the ring does not reuse a page whose change is not yet in the log on
# disk. So the table is read once before the restart, which writes the changed pages to disk.
print()
first = labdb.connect()
labdb.scalar(first, "SELECT count(*) FROM shop.sale")
first.close()
db.stop()
db.start()
conn = labdb.connect()
pat = re.compile(r"Buffers: shared (?:hit=(\d+))? ?(?:read=(\d+))?")
for t in ("shop.sale", "shop.sale", "shop.sale", "food.product", "food.product"):
    plan = [r[0] for r in labdb.rows(conn, "EXPLAIN (ANALYZE, BUFFERS, COSTS OFF) SELECT count(*) FROM " + t)]
    m = next(pat.search(l) for l in plan if pat.search(l))
    print("scan of %-13s shared buffers: hit %5s, read %5s" % (t, m.group(1) or 0, m.group(2) or 0))
    conn.rollback()
