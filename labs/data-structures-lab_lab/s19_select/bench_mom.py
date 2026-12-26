"""bench_mom.py: the median of medians measured in Python (Session 19, an extension), as bench_mom.c with smaller
sizes: its comparisons and time against quickselect, on random keys and on inputs of several kinds."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from qselect import Counter, quickselect, quickselect3  # noqa: E402
from mom import mom_select  # noqa: E402

RUNS = 3


def run_mom(keys, k, cnt):
    a = list(keys)
    return mom_select(a, 0, len(a), k, cnt)


def run_qs3(keys, k, cnt, r):
    return quickselect3(list(keys), k, cnt, r)


print("the median of n random keys below 2^31 (seed 67): the median of medians against quickselect")
print("with three-way partitioning; c/n: comparisons a key (quickselect3: mean of %d runs);" % RUNS)
print("times: median of %d runs" % RUNS)
print("%9s %8s %8s %10s %11s" % ("n", "mom c/n", "qs3 c/n", "mom ms", "qs3 ms"))
r = Rng(67)
for n in (10000, 100000, 1000000):
    keys = [r.next() >> 33 for _ in range(n)]
    cm, c3 = Counter(), Counter()
    if run_mom(keys, n // 2, cm) != run_qs3(keys, n // 2, Counter(), r):
        raise SystemExit("mom_select and quickselect3 differ")
    tm = best_of(RUNS, run_mom, keys, n // 2, Counter())
    t3 = best_of(RUNS, run_qs3, keys, n // 2, c3, r)
    print("%9d %8.2f %8.2f %10.2f %11.2f" % (n, cm.compares / n, c3.compares / RUNS / n, 1e3 * tm, 1e3 * t3))

print("\nthe median of n = 100000 keys of several kinds (seed 68): comparisons a key; quickselect")
print("with Lomuto's partition is not run on the last two, where it needs of the order of n^2")
print("%-26s %8s %8s %8s" % ("input", "mom", "qs3", "lomuto"))
n = 100000
r = Rng(68)
kinds = [("random below 2^31", lambda i: r.next() >> 33), ("increasing 0 .. n-1", lambda i: i),
         ("decreasing n-1 .. 0", lambda i: n - 1 - i), ("up then down", lambda i: i if i < n // 2 else n - 1 - i),
         ("keys 0 .. 9", lambda i: r.below(10)), ("all keys equal", lambda i: 7)]
for j, (name, key) in enumerate(kinds):
    keys = [key(i) for i in range(n)]
    cm, c3, cl = Counter(), Counter(), Counter()
    want = sorted(keys)[n // 2]
    if run_mom(keys, n // 2, cm) != want or run_qs3(keys, n // 2, c3, r) != want:
        raise SystemExit("mom_select, quickselect3 and sorted differ")
    if j < 4:
        quickselect(list(keys), n // 2, cl, r)
        print("%-26s %8.2f %8.2f %8.2f" % (name, cm.compares / n, c3.compares / n, cl.compares / n))
    else:
        print("%-26s %8.2f %8.2f %8s" % (name, cm.compares / n, c3.compares / n, "-"))
