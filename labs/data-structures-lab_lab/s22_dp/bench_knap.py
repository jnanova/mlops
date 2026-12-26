"""bench_knap.py: the 0/1 knapsack measured in Python (Session 22), as bench_knap.c with smaller sizes: the items of
data/items.txt by the table, by the search of all sets and by a greedy rule, and the time of the table as the
weights are written in smaller units."""
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
import bench  # noqa: E402,F401  (a step not written yet stops the benchmark with one line)
from knap import knap_table, knap_items, knap_value, knap_brute  # noqa: E402


def greedy(wt, v, W):
    """The greedy rule of Lecture 31 for whole items: the best value per unit of weight first, each item that fits."""
    val = 0
    for i in sorted(range(len(wt)), key=lambda i: (-v[i] / wt[i], i)):
        if wt[i] <= W:
            W -= wt[i]
            val += v[i]
    return val


knap_items(knap_table([1, 3, 4, 5], [1, 4, 5, 7], 7), [1, 3, 4, 5], 7)
with open(os.path.join(HERE, "..", "data", "items.txt")) as f:
    W = int(f.readline())
    rows = [line.split() for line in f if line.strip()]
names, wt, v = [r[0] for r in rows], [int(r[1]) for r in rows], [int(r[2]) for r in rows]
n = len(wt)
t0 = time.perf_counter()
K = knap_table(wt, v, W)
tt = time.perf_counter() - t0
out = knap_items(K, wt, W)
print("../data/items.txt: %d items, capacity %d" % (n, W))
print("the table (%d x %d entries, %.3f ms): value %d with the items" % (n + 1, W + 1, 1e3 * tt, K[n][W]))
print("  " + " ".join(names[i] for i in reversed(out)))
print("  of weight %d" % sum(wt[i] for i in out))
t0 = time.perf_counter()
bb = knap_brute(wt, v, W)
print("the search of all %d sets: value %d (%.1f ms)" % (1 << n, bb, 1e3 * (time.perf_counter() - t0)))
print("greedy by value per unit of weight: value %d" % greedy(wt, v, W))
total = sum(wt)
K = knap_table(wt, v, total)
gaps = [(K[n][c] - greedy(wt, v, c), c) for c in range(1, total + 1)]
worst, wc = max((g, -c) for g, c in gaps)
print("every capacity from 1 to %d, from the last row of one table: greedy falls short\n"
      "for %d of them, most at capacity %d (%d against %d, %.1f%% less)"
      % (total, sum(1 for g, c in gaps if g > 0), -wc, K[n][-wc] - worst, K[n][-wc], 100 * worst / K[n][-wc]))

print("\nthe same items with the weights and the capacity in units s times smaller: the\n"
      "best value in one row of W + 1 entries; the full table would need (n+1)(W+1) entries")
print("%8s %10s %8s %12s %12s %13s" % ("s", "W", "value", "one row ms", "row MB", "table MB"))
for s in (1, 10, 100, 1000, 10000):
    ws = [x * s for x in wt]
    t0 = time.perf_counter()
    val = knap_value(ws, v, W * s)
    t = time.perf_counter() - t0
    print("%8d %10d %8d %12.3f %12.2f %13.2f" % (s, W * s, val, 1e3 * t, 8.0 * (W * s + 1) / 1e6,
                                                8.0 * (n + 1) * (W * s + 1) / 1e6))
print()
