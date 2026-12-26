"""bench_dsu.py: disjoint sets measured in Python (Session 16), as bench_dsu.c with smaller sizes: union by rank and
path compression on random unions and on a bad order, the regions of data/image.txt, and the percolation threshold of
a square grid."""
import os
import statistics
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
import bench  # noqa: E402,F401  (a step not yet written then ends the program with one line)
from rng import Rng  # noqa: E402
from dsu import DSU, dsu_find, dsu_union, dsu_height, label_regions  # noqa: E402

VARIANT = ["neither", "rank", "compression", "both"]


def random_ops(n, v):
    """n unions of random pairs, then n questions "same set?" of random pairs (seed 36), as in bench_dsu.c."""
    d, r = DSU(n, v & 1 == 1, v & 2 == 2), Rng(36)
    t0 = time.perf_counter()
    for _ in range(n):
        x = r.below(n)
        dsu_union(d, x, r.below(n))
    for _ in range(n):
        x = r.below(n)
        y = r.below(n)
        dsu_find(d, x)
        dsu_find(d, y)
    t = time.perf_counter() - t0
    return d.steps / (4 * n), dsu_height(d), t


def bad_ops(n, v):
    """union(i+1, i) for i = 0 .. n-2, then n finds of random elements (seed 37)."""
    d, r = DSU(n, v & 1 == 1, v & 2 == 2), Rng(37)
    t0 = time.perf_counter()
    for i in range(n - 1):
        dsu_union(d, i + 1, i)
    h = dsu_height(d)
    t1 = time.perf_counter()
    for _ in range(n):
        dsu_find(d, r.below(n))
    t = time.perf_counter() - t1 + (t1 - t0)
    return d.steps / (3 * n - 2), h, t


def threshold(n, r):
    """Open the sites of an n x n grid in a random order until the top row is joined to the bottom row; the fraction
    of the sites open then."""
    N = n * n
    top, bottom = N, N + 1
    order = list(range(N))
    r.shuffle(order)
    is_open = [False] * N
    d = DSU(N + 2)
    k = 0
    while dsu_find(d, top) != dsu_find(d, bottom):
        s = order[k]
        k += 1
        row, c = divmod(s, n)
        is_open[s] = True
        if row == 0:
            dsu_union(d, s, top)
        if row == n - 1:
            dsu_union(d, s, bottom)
        if row > 0 and is_open[s - n]:
            dsu_union(d, s, s - n)
        if row + 1 < n and is_open[s + n]:
            dsu_union(d, s, s + n)
        if c > 0 and is_open[s - 1]:
            dsu_union(d, s, s - 1)
        if c + 1 < n and is_open[s + 1]:
            dsu_union(d, s, s + 1)
    return k / N


print("n random unions, then n random questions \"same set?\" (seed 36): links followed by a find, the height of the"
      "\ntallest tree at the end, and the time of an operation (a union or a question)")
print("%9s %13s %12s %8s %12s" % ("n", "variant", "steps", "height", "ns an"))
print("%9s %13s %12s %8s %12s" % ("", "", "a find", "", "operation"))
for n in (1000, 10000, 100000):
    for v in range(4):
        if v == 0 and n > 10000:
            print("%9d %13s %12s   (skipped: the steps grow like n, so this would take minutes)" % (n, VARIANT[v], ""))
            continue
        s, h, t = random_ops(n, v)
        print("%9d %13s %12.2f %8d %12.0f" % (n, VARIANT[v], s, h, 1e9 * t / (2 * n)))

print("\nthe bad order: union(i+1, i) for i = 0 .. n-2, then n finds of random elements (seed 37)")
print("%9s %13s %12s %8s %10s %8s" % ("n", "variant", "steps", "height", "ms", "ratio"))
print("%9s %13s %12s %8s" % ("", "", "a find", ""))
for v in range(4):
    prev = None
    for n in (1000, 2000, 4000):
        s, h, t = bad_ops(n, v)
        print("%9d %13s %12.2f %8d %10.2f %8s" % (n, VARIANT[v], s, h, 1e3 * t, "" if prev is None else
                                                  "%.2f" % (t / prev)))
        prev = t

with open(os.path.join(HERE, "..", "data", "image.txt")) as f:
    rows = [line.rstrip("\r\n") for line in f if line.strip()]
h, w = len(rows), len(rows[0])
d = DSU(h * w)
k, label = label_regions(d, rows)
pixels = sum(row.count("#") for row in rows)
print("\nthe regions of data/image.txt (%d x %d pixels, %d of them '#'): %d regions, %d links followed" %
      (h, w, pixels, k, d.steps))
sym = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
for rr in range(h):
    print("".join("." if label[rr * w + c] < 0 else sym[label[rr * w + c] % 62] for c in range(w)))
print("sizes: " + " ".join("%s%d" % (sym[i % 62], label.count(i)) for i in range(k)))

print("\npercolation: the sites of an n x n grid opened in a random order until the top row is joined to the bottom "
      "row;\nthe fraction of sites open then, over 100 grids of each size (seed 38)")
print("%6s %10s %10s %10s %10s %10s" % ("n", "mean", "smallest", "largest", "spread", "ms a grid"))
r = Rng(38)
for n in (25, 50, 100):
    t0 = time.perf_counter()
    ps = [threshold(n, r) for _ in range(100)]
    t = time.perf_counter() - t0
    print("%6d %10.4f %10.4f %10.4f %10.4f %10.2f" % (n, statistics.fmean(ps), min(ps), max(ps),
                                                       statistics.pstdev(ps), 1e3 * t / 100))
