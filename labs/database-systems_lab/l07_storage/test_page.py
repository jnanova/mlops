"""Tests of Lab 7, part 1: page.py and per_page.sql, checked against the pages of PostgreSQL itself.
Run: make test (or python3 test_page.py)."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, raises, report  # noqa: E402
import labdb  # noqa: E402
import page  # noqa: E402

conn = labdb.connect()
labdb.script(conn, "setup.sql")


def raw(n):
    r = bytes(labdb.scalar(conn, "SELECT get_raw_page('l07.p', %s)", (n,)))
    conn.commit()
    return r


def pg_items(n):
    r = [tuple(x) for x in labdb.rows(conn, "SELECT lp, lp_off, lp_flags, lp_len FROM heap_page_items("
                                            "get_raw_page('l07.p', %s))", (n,))]
    conn.commit()
    return r


# 7.1, 7.2
check_eq(page.lp_unpack(8128 | 1 << 15 | 64 << 17), (8128, 1, 64), "unpack a normal line pointer")
check_eq(page.lp_unpack(0), (0, 0, 0), "an unused one")
rng = random.Random(402)
vals = [(rng.randrange(1 << 15), rng.randrange(4), rng.randrange(1 << 15)) for _ in range(1000)]
check(all(page.lp_unpack(page.lp_pack(*v)) == v for v in vals), "pack then unpack: 1000 random line pointers")
check_eq(page.lp_pack(8128, 1, 64), 8128 + 32768 + 64 * 131072, "pack")
P0 = page.Page(raw(0))
check_eq(P0.items(), pg_items(0), "page 0 of l07.p read byte by byte = heap_page_items")
last = labdb.scalar(conn, "SELECT pg_relation_size('l07.p') / 8192 - 1")
check_eq(page.Page(raw(last)).items(), pg_items(last), "and its last page")

# 7.3
p = page.Page()
check_eq((p.insert(b"x" * 13), p.lower, p.upper, p.lp(1)), (1, 28, 8176, (8176, 1, 13)), "the first record")
check_eq((p.insert(b"y" * 16), p.upper, p.lp(2)), (2, 8160, (8160, 1, 16)), "the second, at a multiple of 8")
p = page.Page()
n = 0
while p.insert(bytes(100)) is not None:
    n += 1
check_eq(n, (8192 - 24) // (104 + 4), "records of 100 bytes in a page: (8192 - 24) // (104 + 4)")
check(p.free() < 104 + 4, "and the room left is too small for one more")

# 7.4
p = page.Page()
recs = [bytes([i]) * rng.randint(1, 120) for i in range(20)]
slots = [p.insert(r) for r in recs]
check_eq([p.get(s) for s in slots], recs, "get returns each record")
p.delete(5)
check_eq((p.get(5), p.lp(5)[1], p.lp(5)[2]), (None, page.DEAD, len(recs[4])), "a deleted slot is DEAD, its length kept")
check_eq([p.get(s) for s in slots if s != 5], [r for i, r in enumerate(recs) if i != 4], "the others are unchanged")
check_eq((p.get(0), p.get(99)), (None, None), "no slot 0 or 99")

# 7.5
for s in (2, 9, 13):
    p.delete(s)
free = p.free()
gained = p.compact()
check_eq(gained, sum(page.align(len(recs[s - 1])) for s in (2, 5, 9, 13)), "compact gains the deleted records' room")
check_eq(p.free(), free + gained, "the free space grows by that")
check_eq([p.get(s) for s in slots if s not in (2, 5, 9, 13)], [r for i, r in enumerate(recs) if i + 1 not in
                                                                (2, 5, 9, 13)], "every live record, in its slot")
check_eq([p.lp(s) for s in (2, 5, 9, 13)], [(0, 0, 0)] * 4, "the dead slots are UNUSED")
check_eq(p.upper, 8192 - sum(page.align(len(r)) for i, r in enumerate(recs) if i + 1 not in (2, 5, 9, 13)),
         "the records are packed at the end")
check_eq(p.insert(b"new"), 2, "an insert reuses the first unused slot")
Q = page.Page(raw(0))
with conn.cursor() as cur:
    cur.execute("DELETE FROM l07.p WHERE ctid IN ('(0,2)', '(0,5)', '(0,9)')")
conn.commit()
for s in (2, 5, 9):
    Q.delete(s)
Q.compact()
conn.autocommit = True
conn.execute("VACUUM l07.p")
conn.autocommit = False
check_eq(Q.items(), pg_items(0), "compact = what VACUUM did to page 0 (every line pointer)")
V = page.Page(raw(0))
check(all(V.get(s) == Q.get(s) or V.get(s)[24:] == Q.get(s)[24:] for s in range(1, V.nslots() + 1)),
      "the same rows (VACUUM also sets bits in the 24-byte row headers)")

# 7.6
labdb.script(conn, "setup.sql")
lens = labdb.rows(conn, "SELECT (ctid::text::point)[0]::int, (ctid::text::point)[1]::int FROM l07.p ORDER BY 1, 2")
items = []
for b in range(labdb.scalar(conn, "SELECT pg_relation_size('l07.p') / 8192")):
    items += [(b, s, n) for s, _, _, n in pg_items(b)]
h = page.HeapFile()
mine = [h.insert(bytes(n)) for b, s, n in items]
check_eq(mine, [(b, s) for b, s, n in items], "rows of the lengths of l07.p's rows land at the same ctids as in "
                                              "PostgreSQL (%d rows, %d pages)" % (len(items), len(h.pages)))
check_eq(h.fetch(mine[-1]), bytes(items[-1][2]), "fetch")
raises(ValueError, h.insert, bytes(8192))

# 7.10
got, cols = labdb.query_file(conn, "per_page.sql")
want = {}
for b, s in lens:
    want.setdefault(b, []).append(s)
check_eq(cols, ["page", "rows", "first_slot", "last_slot"], "the columns")
check_eq(got, [(b, len(v), min(v), max(v)) for b, v in sorted(want.items())], "rows per page")
conn.rollback()
report("test_page")
