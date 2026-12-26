"""bench_qselect.py: selection measured in Python (Session 19), as bench_qselect.c with smaller sizes: quickselect
against sorted(), its comparisons against the rank, Lomuto's against three-way partitioning when keys repeat, the
percentiles of the latencies of a model server, and the k largest by selection against a heap."""
import heapq
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s14_heap"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from qselect import Counter, quickselect, quickselect3, pct_rank, percentiles  # noqa: E402
import heap  # noqa: E402

RUNS = 3


def run_select(f, keys, k, cnt, r):
    return f(list(keys), k, cnt, r)


print("the median of n random keys below 2^31 (seed 63): quickselect with Lomuto's partition")
print("and with three-way partitioning, against sorted(); c/n: comparisons a key, mean of %d runs;" % RUNS)
print("times: median of %d runs (each includes a copy of the list)" % RUNS)
print("%9s %8s %8s %11s %11s %10s" % ("n", "c/n", "c/n 3way", "select ms", "select3 ms", "sorted ms"))
r = Rng(63)
for n in (10000, 100000, 1000000):
    keys = [r.next() >> 33 for _ in range(n)]
    c1, c3 = Counter(), Counter()
    t1 = best_of(RUNS, run_select, quickselect, keys, n // 2, c1, r)
    t3 = best_of(RUNS, run_select, quickselect3, keys, n // 2, c3, r)
    ts = best_of(RUNS, sorted, keys)
    if run_select(quickselect, keys, n // 2, Counter(), r) != sorted(keys)[n // 2]:
        raise SystemExit("quickselect and sorted differ")
    print("%9d %8.2f %8.2f %11.2f %11.2f %10.2f" % (n, c1.compares / RUNS / n, c3.compares / RUNS / n, 1e3 * t1,
                                                    1e3 * t3, 1e3 * ts))

RR = 50
print("\nthe comparisons of quickselect (Lomuto) against the rank k: n = 20000 random keys")
print("(seed 64), mean of %d runs; theory for a = k/n: 2 + 2 (a ln(1/a) + (1-a) ln(1/(1-a)))" % RR)
print("%8s %9s %10s %8s" % ("k/n", "k", "c/n", "theory"))
n = 20000
r = Rng(64)
keys = [r.next() >> 33 for _ in range(n)]
for fr in (0, 0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99, 1):
    k = n - 1 if fr >= 1 else int(fr * n)
    al = k / n
    th = 2 + 2 * ((al * math.log(1 / al) if al > 0 else 0) + ((1 - al) * math.log(1 / (1 - al)) if al < 1 else 0))
    c = Counter()
    for _ in range(RR):
        quickselect(list(keys), k, c, r)
    print("%8.3f %9d %10.3f %8.3f" % (al, k, c.compares / RR / n, th))

print("\nrepeated keys: the median of n = 20000 keys below m (seed 65), Lomuto's partition")
print("against three-way; comparisons a key, mean of %d runs" % RUNS)
print("%11s %10s %10s" % ("m", "lomuto", "three-way"))
n = 20000
r = Rng(65)
for m in (10, 100, 1000, 10000, 1 << 31):
    keys = [r.below(m) for _ in range(n)]
    c1, c3 = Counter(), Counter()
    for _ in range(RUNS):
        quickselect(list(keys), n // 2, c1, r)
        quickselect3(list(keys), n // 2, c3, r)
    print("%11d %10.2f %10.2f" % (m, c1.compares / RUNS / n, c3.compares / RUNS / n))

print("\nthe percentiles of the response times in ../data/latencies.txt (microseconds);")
print("times: median of %d runs" % RUNS)
with open(os.path.join(HERE, "..", "data", "latencies.txt")) as f:
    lat = [int(line) for line in f]
n = len(lat)
bps = [5000, 9000, 9900, 9990]


def by_sorting(x):
    s = sorted(x)
    return [s[pct_rank(bp, len(s))] for bp in bps]


def fresh_copies(x, cnt, r):
    return [quickselect3(list(x), pct_rank(bp, len(x)), cnt, r) for bp in bps]


r, cf, cp = Rng(69), Counter(), Counter()
ps = by_sorting(lat)
if fresh_copies(lat, Counter(), r) != ps or percentiles(lat, bps, Counter(), r) != ps:
    raise SystemExit("the three ways give different percentiles")
ts = best_of(RUNS, by_sorting, lat)
tf = best_of(RUNS, fresh_copies, lat, cf, r)
tp = best_of(RUNS, percentiles, lat, bps, cp, r)
print("%-44s %11s %8s" % ("method", "compares", "ms"))
print("%-44s %11s %8.2f" % ("copy, sorted(), read the four ranks", "-", 1e3 * ts))
print("%-44s %11d %8.2f" % ("four quickselect3, each on a fresh copy", cf.compares // RUNS, 1e3 * tf))
print("%-44s %11d %8.2f" % ("percentiles(): one copy, from the last rank", cp.compares // RUNS, 1e3 * tp))
print("%d times: p50 %d, p90 %d, p99 %d, p99.9 %d" % (n, *ps))
mean = sum(lat) / n
print("mean %.0f, which is %.2f times the median" % (mean, mean / ps[0]))

print("\nthe k largest of n = 200000 random keys below 2^31 (seed 66), in decreasing order:")
print("top_k of Session 14 (a min-heap of k items), quickselect3 for rank n-k and then sorted()")
print("of the k keys above it, and heapq.nlargest of the library; times: median of %d runs" % RUNS)
print("%8s %12s %10s %12s %10s %12s" % ("k", "heap c", "heap ms", "select c", "select ms", "nlargest ms"))
n = 200000
r = Rng(66)
keys = [r.next() >> 33 for _ in range(n)]
items = [(x, i) for i, x in enumerate(keys)]


def by_selection(x, k, cnt, r):
    a = list(x)
    quickselect3(a, len(a) - k, cnt, r)
    return sorted(a[len(a) - k:], reverse=True)


for k in (10, 100, 1000, 10000):
    ch, cs = heap.Counter(), Counter()
    th = best_of(RUNS, heap.top_k, items, k, ch)
    tsel = best_of(RUNS, by_selection, keys, k, cs, r)
    tn = best_of(RUNS, heapq.nlargest, k, keys)
    if [p for p, _ in heap.top_k(items, k, heap.Counter())] != by_selection(keys, k, Counter(), r) \
            or heapq.nlargest(k, keys) != by_selection(keys, k, Counter(), r):
        raise SystemExit("top_k, selection and nlargest differ")
    print("%8d %12d %10.2f %12d %10.2f %12.2f" % (k, ch.compares // RUNS, 1e3 * th, cs.compares // RUNS, 1e3 * tsel,
                                                  1e3 * tn))
print()                                                 # a blank line before the output of bench_mom
