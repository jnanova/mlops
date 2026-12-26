"""bench_bst.py: the shape of a binary search tree measured in Python (Session 13), as bench_bst.c, with smaller
sizes; then a recursion limit met, and our tree against a sorted list with bisect."""
import bisect
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from bst import Bst, bst_insert, bst_contains, bst_inorder, bst_range, bst_height  # noqa: E402


def build(keys):
    t = Bst()
    for k in keys:
        bst_insert(t, k)
    return t


def search_all(t, keys):
    for k in keys:
        bst_contains(t, k)


print("random insertion orders (keys 0 .. n-1 shuffled): the height and the comparisons of a successful search")
print("averaged over 100000/n trees; the times are the median of 3 runs on the last tree")
print("%9s %6s %8s %8s %12s %14s %11s %11s" % ("n", "trees", "height", "log2 n", "compares a", "2(1+1/n)H_n-3",
                                               "insert ns", "search ns"))
print("%9s %6s %8s %8s %12s %14s %11s %11s" % ("", "", "", "", "search", "", "a key", "a key"))
n = 1000
while n <= 100000:
    r, trees, hsum, csum = Rng(22), 100000 // n, 0, 0
    for _ in range(trees):
        keys = list(range(n))
        r.shuffle(keys)
        t = build(keys)
        t.compares = 0
        search_all(t, keys)
        hsum += bst_height(t)
        csum += t.compares / n
    tb, ts = best_of(3, build, keys), best_of(3, search_all, t, keys)
    H = sum(1 / i for i in range(1, n + 1))
    print("%9d %6d %8.1f %8.1f %12.2f %14.2f %11.1f %11.1f" % (n, trees, hsum / trees, math.log2(n), csum / trees,
                                                              2 * (1 + 1 / n) * H - 3, 1e9 * tb / n, 1e9 * ts / n))
    n *= 10

print()
print("increasing insertion order (0, 1, 2, ...)")
print("%9s %7s %16s %10s %7s" % ("n", "height", "compares/insert", "ms", "ratio"))
prev = None
for n in (500, 1000, 2000, 4000):
    tb = best_of(3, build, range(n))
    t = build(range(n))
    print("%9d %7d %16.1f %10.1f %7s" % (n, bst_height(t), t.compares / n, 1e3 * tb, "%.2f" % (tb / prev) if prev else ""))
    prev = tb

print()
print("range queries on a random tree of 100000 keys (0 .. 99999), 100 queries of each width")
print("%9s %12s %14s" % ("width", "keys found", "nodes visited"))
r = Rng(23)
keys = list(range(100000))
r.shuffle(keys)
t = build(keys)
for w in (10, 100, 1000, 10000):
    found, t.visits = 0, 0
    for q in range(100):
        lo = r.below(100000 - w + 1)
        found += len(bst_range(t, lo, lo + w - 1))
    print("%9d %12.1f %14.1f" % (w, found / 100, t.visits / 100))
print("(the tree has height %d)" % bst_height(t))

print()
t = build(range(2000))
try:
    bst_inorder(t)
    print("in-order walk of the increasing tree of 2000 keys: done")
except RecursionError as e:
    print("in-order walk of the increasing tree of 2000 keys: RecursionError (%s)" % e)

print()
print("our tree against a sorted list with bisect: n random keys inserted, then each searched once")
print("%9s %14s %14s %14s %14s" % ("n", "tree insert ms", "insort ms", "tree search ms", "bisect ms"))


def insort_all(keys):
    a = []
    for k in keys:
        bisect.insort(a, k)
    return a


def bisect_all(a, keys):
    for k in keys:
        i = bisect.bisect_left(a, k)
        i < len(a) and a[i] == k


for n in (10000, 100000):
    keys = list(range(n))
    Rng(24).shuffle(keys)
    t, a = build(keys), insort_all(keys)
    print("%9d %14.1f %14.1f %14.1f %14.1f" % (n, 1e3 * best_of(3, build, keys), 1e3 * best_of(3, insort_all, keys),
                                               1e3 * best_of(3, search_all, t, keys),
                                               1e3 * best_of(3, bisect_all, a, keys)))
