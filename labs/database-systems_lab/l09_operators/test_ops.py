"""Tests of Lab 9, part 1: ops.py, on product and sales rows, with the pages read and written counted.
Run: make test."""
import math
import os
import random
import sys
from collections import Counter
from operator import itemgetter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import ops  # noqa: E402

conn = labdb.connect()
R = [tuple(r) for r in labdb.rows(conn, "SELECT code, food_group FROM food.product ORDER BY random()")]
S = [tuple(r) for r in labdb.rows(conn, "SELECT code, qty FROM shop.sale WHERE sale_id % 25 = 0 ORDER BY sale_id")]
conn.rollback()
k0 = itemgetter(0)


def fresh(P=40):
    d = ops.Disk(P)
    d.store("R", R)
    d.store("S", S)
    return d


def sort_passes(N, M):
    return 1 + (math.ceil(math.log(math.ceil(N / M), M - 1) - 1e-12) if N > M else 0)


# 9.1, 9.2
for M in (3, 5, 20, 400):
    d = fresh()
    N = d.pages("S")
    out, passes = ops.external_sort(d, "S", k0, M)
    check_eq(d.rows(out), sorted(S, key=k0), "M = %d: sorted, and stable" % M)
    check_eq(passes, sort_passes(N, M), "M = %d: %d passes over %d pages" % (M, passes, N))
    check_eq((d.reads, d.writes), (N * passes, N * passes), "M = %d: each pass reads and writes every page" % M)
    check_eq(sorted(d.tables), sorted(["R", "S", out]), "M = %d: the merged runs are dropped" % M)
d = fresh()
check_eq(len(ops.make_runs(d, "S", k0, 7)), math.ceil(d.pages("S") / 7), "pass 0: one run for every 7 pages")

want = Counter()
byk = {}
for r in R:
    byk.setdefault(r[0], []).append(r)
for s in S:
    for r in byk.get(s[0], []):
        want[r + s] += 1
NR, NS = math.ceil(len(R) / 40), math.ceil(len(S) / 40)

# 9.3
for M in (4, 30, 300):
    d = fresh()
    got = ops.block_nested_loop(d, "R", "S", k0, k0, M)
    check_eq(Counter(got), want, "block nested loops, M = %d: the join" % M)
    check_eq((d.reads, d.writes), (NR + math.ceil(NR / (M - 2)) * NS, 0), "  reads N_R + ceil(N_R/(M-2)) N_S")

# 9.4
for M in (5, 40):
    d = fresh()
    got = ops.sort_merge_join(d, "R", "S", k0, k0, M)
    check_eq(Counter(got), want, "sort-merge, M = %d: the join" % M)
    sort_io = 2 * NR * sort_passes(NR, M) + 2 * NS * sort_passes(NS, M)
    check(sort_io + NS <= d.io <= sort_io + NR + NS, "  I/O %d: the two sorts (%d) and at most one read of each"
          % (d.io, sort_io))
    check_eq(sorted(d.tables), ["R", "S"], "  the sorted copies are dropped")

# 9.5
for M in (8, 60):
    d = fresh()
    got = ops.grace_hash_join(d, "R", "S", k0, k0, M)
    check_eq(Counter(got), want, "grace hash join, M = %d: the join" % M)
    B = M - 1
    parts = sum(math.ceil(sum(ops.bucket(k0(r), B) == i for r in T) / 40) for T in (R, S) for i in range(B))
    check_eq((d.reads, d.writes), (NR + NS + parts, parts), "  reads N_R + N_S + the partitions, writes them once")
    check_eq(sorted(d.tables), ["R", "S"], "  the partitions are dropped")
d = ops.Disk(2)
d.store("A", [(1, "a"), (1, "b"), (2, "c")])
d.store("B", [(1, "x"), (3, "y"), (1, "z")])
w = Counter([(1, "a", 1, "x"), (1, "b", 1, "x"), (1, "a", 1, "z"), (1, "b", 1, "z")])
check_eq([Counter(f(d, "A", "B", k0, k0, 3)) for f in (ops.block_nested_loop, ops.sort_merge_join,
                                                       ops.grace_hash_join)], [w] * 3, "duplicate keys on both sides")
report("test_ops")
