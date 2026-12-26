"""bench_lsort.py: sorting in linear time measured in Python (Session 18), as bench_lsort.c with smaller sizes:
counting sort against sorted() as k grows, radix sort against sorted(), and the latencies of a model server."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from lsort import counting_sort, radix_sort  # noqa: E402


def radix_buckets(a):
    """Radix sort written the Python way: 256 lists for each pass, joined again in order."""
    for shift in range(0, 32, 8):
        buckets = [[] for _ in range(256)]
        for x in a:
            buckets[(x >> shift) & 255].append(x)
        a = [x for b in buckets for x in b]
    return a


def by_key(recs):
    return sorted(recs, key=lambda rec: rec[0])      # stable: equal keys keep their order, as in counting sort


print("counting sort of n = 100000 records (key, val) with keys 0 .. k-1 (seed 52) against sorted(key=...);")
print("times: median of 3 runs")
print("%9s %9s %11s %9s %10s" % ("n", "k", "counting ms", "ns a rec", "sorted ms"))
r = Rng(52)
n = 100000
k = 16
while k <= 1 << 20:
    recs = [(r.below(k), i) for i in range(n)]
    out = counting_sort(recs, k)
    if out != by_key(recs):
        raise SystemExit("counting_sort and sorted differ")
    tc = best_of(3, counting_sort, recs, k)
    ts = best_of(3, by_key, recs)
    print("%9d %9d %11.2f %9.1f %10.2f" % (n, k, 1e3 * tc, 1e9 * tc / n, 1e3 * ts))
    k *= 16

print("\nn random keys below 2^31 (seed 53): our radix_sort, radix sort with lists of buckets, and sorted();")
print("ns a key; times: median of 3 runs")
print("%9s %10s %10s %10s" % ("n", "radix", "buckets", "sorted"))
r = Rng(53)
for n in (10000, 100000, 1000000):
    keys = [r.next() >> 33 for _ in range(n)]
    want = sorted(keys)
    if radix_sort(keys) != want or radix_buckets(keys) != want:
        raise SystemExit("radix sort and sorted differ")
    t = [best_of(3, f, keys) for f in (radix_sort, radix_buckets, sorted)]
    print("%9d %10.1f %10.1f %10.1f" % (n, 1e9 * t[0] / n, 1e9 * t[1] / n, 1e9 * t[2] / n))

print("\nthe response times of ../data/latencies.txt, in microseconds, sorted")
with open(os.path.join(HERE, "..", "data", "latencies.txt")) as f:
    lat = [int(line) for line in f]
a = radix_sort(lat)
if a != sorted(lat):
    raise SystemExit("radix sort and sorted differ")
n = len(a)
print("%d times: radix_sort %.1f ms, buckets %.1f ms, sorted %.1f ms" % (
    n, 1e3 * best_of(3, radix_sort, lat), 1e3 * best_of(3, radix_buckets, lat), 1e3 * best_of(3, sorted, lat)))
r50, r99 = (n + 1) // 2 - 1, (99 * n + 99) // 100 - 1          # ceil(p n / 100) - 1, as in Session 19
print("smallest %d, largest %d" % (a[0], a[-1]))
print("50th percentile (rank %d) %d, 99th percentile (rank %d) %d" % (r50, a[r50], r99, a[r99]))
