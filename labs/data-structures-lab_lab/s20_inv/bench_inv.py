"""bench_inv.py: counting inversions measured in Python (Session 20), as bench_inv.c with smaller sizes: testing
every pair against merge sort, the input order and insertion sort, and Kendall's tau of two rankings."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s02_isort"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from isort import isort  # noqa: E402
from inv import inv_brute, sort_count, kendall_tau  # noqa: E402
import time  # noqa: E402

print("the inversions of n random keys below 2^31 (seed 73), by testing every pair and by")
print("merge sort; ratio: inversions / (n(n-1)/4), their expected number; median of 3 runs")
print("%9s %16s %7s %11s %10s" % ("n", "inversions", "ratio", "pairs ms", "merge ms"))
r = Rng(73)
for n in (250, 500, 1000, 2000, 4000, 10000, 100000):
    keys = [r.next() >> 33 for _ in range(n)]
    c = sort_count(keys)[1]
    tm = best_of(3, sort_count, keys)
    ratio = c / (n * (n - 1) / 4)
    if n <= 4000:
        if inv_brute(keys) != c:
            raise SystemExit("the two counts differ")
        tb = best_of(3, inv_brute, keys)
        print("%9d %16d %7.4f %11.2f %10.3f" % (n, c, ratio, 1e3 * tb, 1e3 * tm))
    else:
        print("%9d %16d %7.4f %11s %10.3f" % (n, c, ratio, "-", 1e3 * tm))

n = 100000
print("\nthe order of the input, n = %d (seed 75): merge sort takes O(n log n) in any" % n)
print("order; insertion sort (Session 2) shifts a key once for each inversion, and is not run")
print("where that would take hours; times: merge sort, median of 3 runs; insertion sort, 1 run")
print("%-22s %16s %10s %12s" % ("input", "inversions", "merge ms", "insertion ms"))
r = Rng(75)
for kind in ("increasing", "nearly sorted", "the smallest key last", "random", "decreasing"):
    if kind == "the smallest key last":
        keys = [(i + 1) % n for i in range(n)]
    elif kind == "random":
        keys = [r.next() >> 33 for _ in range(n)]
    elif kind == "decreasing":
        keys = list(range(n - 1, -1, -1))
    else:
        keys = list(range(n))
    if kind == "nearly sorted":
        for _ in range(n // 100):                       # swap 1% of the keys with their right neighbour
            i = r.below(n - 1)
            keys[i], keys[i + 1] = keys[i + 1], keys[i]
    c = sort_count(keys)[1]
    tm = best_of(3, sort_count, keys)
    if c <= 10 ** 7:
        a = list(keys)
        t0 = time.perf_counter()
        moves = isort(a)[1]
        ti = time.perf_counter() - t0
        if moves - (n - 1) != c:
            raise SystemExit("insertion sort's shifts differ from the inversions")
        print("%-22s %16d %10.2f %12.2f" % (kind, c, 1e3 * tm, 1e3 * ti))
    else:
        print("%-22s %16d %10.2f %12s" % (kind, c, 1e3 * tm, "-"))

print("\nthe two rankings of ../data/rankings.txt")
with open(os.path.join(HERE, "..", "data", "rankings.txt")) as f:
    ra, rb = [line.split() for line in f if line.strip()]
tau = kendall_tau(ra, rb)
m = len(ra)
print("%d items, %.0f of the %d pairs ordered differently, Kendall's tau %.4f" % (
    m, (1 - tau) * m * (m - 1) / 4, m * (m - 1) // 2, tau))

n = 20000
print("\ntwo models score n = %d items: A gives item i the score i, B adds a noise from 0" % n)
print("to w-1 (seed 76); Kendall's tau of their rankings, and its expected value")
print("%9s %10s %10s %10s" % ("w", "w/n", "tau", "expected"))
r = Rng(76)
a = list(range(n))
w = 1
while w <= 2000000:
    scored = sorted((i + r.below(w), i) for i in range(n))     # by score, then by item
    b = [i for _, i in scored]
    e = sum((n - d) * (w - d) * (w - d - 1) / (2 * w * w) for d in range(1, min(n, w - 1)))
    print("%9d %10.4f %10.4f %10.4f" % (w, w / n, kendall_tau(a, b), 1 - 4 * e / (n * (n - 1))))
    w *= 10
