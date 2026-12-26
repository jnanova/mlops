"""Tests of Lab 7, part 2: bufpool.py against small versions written here. Run: make test."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import bufpool  # noqa: E402


def ref_lru(n, trace, mru=False):
    pool, hits = [], 0                        # the most recent last
    for p in trace:
        if p in pool:
            hits += 1
            pool.remove(p)
        elif len(pool) == n:
            pool.pop(-1 if mru else 0)
        pool.append(p)
    return hits, pool


def ref_clock(n, trace):
    frames, bits, hand, hits = [None] * n, [0] * n, 0, 0
    for p in trace:
        if p in frames:
            bits[frames.index(p)] = 1
            hits += 1
            continue
        if None in frames:
            i = frames.index(None)
            frames[i], bits[i] = p, 1
            continue
        while bits[hand]:
            bits[hand] = 0
            hand = (hand + 1) % n
        frames[hand], bits[hand] = p, 1
        hand = (hand + 1) % n
    return hits, frames


rng = random.Random(402)
ok = {"LRU": True, "Clock": True, "MRU": True}
for _ in range(300):
    n = rng.randint(1, 8)
    trace = [rng.randint(0, 12) for _ in range(rng.randint(1, 60))]
    a, b, c = bufpool.LRU(n), bufpool.Clock(n), bufpool.MRU(n)
    ok["LRU"] &= (bufpool.run(a, trace), list(a.frames)) == ref_lru(n, trace)
    ok["MRU"] &= (bufpool.run(c, trace), list(c.frames)) == ref_lru(n, trace, mru=True)
    hb, fb = ref_clock(n, trace)
    ok["Clock"] &= bufpool.run(b, trace) == hb and sorted(b.page) == sorted(x for x in fb if x is not None)
for k in ("LRU", "Clock", "MRU"):
    check(ok[k], "%s: the same hits and pages as a simple version, on 300 random traces" % k)

flood = bufpool.scan_trace(101, 5)
check_eq(bufpool.run(bufpool.LRU(100), flood), 0, "sequential flooding: 101 pages, 100 frames, LRU never hits")
check_eq(bufpool.run(bufpool.Clock(100), flood), 0, "nor does the clock")
check_eq(bufpool.run(bufpool.MRU(100), flood), ref_lru(100, flood, mru=True)[0], "MRU hits on most pages")
check(bufpool.run(bufpool.MRU(100), flood) > 350, "(more than 350 of the 405 re-reads)")
z = bufpool.zipf_trace(1000, 20000)
check(bufpool.run(bufpool.LRU(100), z) > bufpool.run(bufpool.MRU(100), z), "on lookups, LRU beats MRU")
report("test_bufpool")
