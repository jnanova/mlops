"""bench_quick.py: quicksort measured in Python (Session 17), as bench_quick.c with smaller sizes: comparisons and
depth on random keys, increasing keys and Python's limit on recursion, and repeated keys; merge sort (Session 4) and
sorted() for comparison. The seeds are those of bench_quick.c, so the counts for the same n are the same."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s04_msort"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from msort import msort  # noqa: E402
from quick import Stats, PIVOT_LAST, PIVOT_RANDOM, quick_sort, quick_sort3  # noqa: E402


def run(how, keys, reps=3):
    """Sorts a copy of keys with sort how, reps times; the pivots of every run come from seed 44. Returns the median
    time and the counts (compares, depth) of one run."""
    out = {}

    def once():
        a, st, r = list(keys), Stats(), Rng(44)
        if how == "last":
            quick_sort(a, PIVOT_LAST, st)
        elif how == "random":
            quick_sort(a, PIVOT_RANDOM, st, r)
        elif how == "3way":
            quick_sort3(a, st, r)
        elif how == "merge":
            s = {"comparisons": 0, "max_depth": 0}
            a = msort(a, s)
            st.compares, st.max_depth = s["comparisons"], s["max_depth"]
        else:
            a = sorted(a)
            st.compares, st.max_depth = None, None
        out["st"], out["ok"] = st, all(a[i - 1] <= a[i] for i in range(1, len(a)))
    t = best_of(reps, once)
    if not out["ok"]:
        raise SystemExit(how + " did not sort")
    return t, out["st"]


def expected(n):
    return 2 * (n + 1) * sum(1 / k for k in range(1, n + 1)) - 4 * n


print("n distinct keys in random order (seed 43), as bench_quick.c; times: median of 5 runs")
print("%9s %-7s %12s %9s %6s %7s %9s" % ("n", "sort", "compares", "/expected", "depth", "log2 n", "ns a key"))
for n in (1000, 10000, 100000):
    keys = list(range(n))
    Rng(43).shuffle(keys)
    for how in ("last", "random", "3way", "merge", "sorted"):
        t, st = run(how, keys, 5)
        if st.compares is None:
            print("%9d %-7s %12s %9s %6s %7.2f %9.1f" % (n, how, "-", "-", "-", math.log2(n), 1e9 * t / n))
        else:
            print("%9d %-7s %12d %9.3f %6d %7.2f %9.1f" % (n, how, st.compares, st.compares / expected(n),
                                                         st.max_depth, math.log2(n), 1e9 * t / n))

print("\nincreasing input (0 .. n-1 in order), last pivot against random pivot; times: median of 3 runs")
print("%9s %13s %13s %7s %9s %11s %6s %9s" % ("n", "last pivot:", "compares", "depth", "ms", "random:", "depth", "ms"))
print("%9s %13s %13s %7s %9s %11s" % ("", "", "", "", "", "compares"))
for n in (250, 500, 900, 2000):
    keys = list(range(n))
    tr, sr = run("random", keys)
    try:
        tl, sl = run("last", keys)
        print("%9d %13s %13d %7d %9.2f %11d %6d %9.3f" % (n, "", sl.compares, sl.max_depth, 1e3 * tl,
                                                         sr.compares, sr.max_depth, 1e3 * tr))
    except RecursionError:
        print("%9d %13s %14s %6s %9s %11d %6d %9.3f" % (n, "", "RecursionError", "-", "-", sr.compares, sr.max_depth,
                                                        1e3 * tr))
print("(RecursionError: Python allows about %d levels of recursion)" % sys.getrecursionlimit())

# Lomuto's partition on repeated keys recurses once for every key that equals the pivot, so the depth reaches n.
# Python stops a program at 1000 levels of recursion; for this experiment only, the limit is raised.
sys.setrecursionlimit(10000)
n = 4000
print("\nrepeated keys: n = %d keys drawn from 0 .. k-1 (seed 45); compares a key; recursion limit raised to %d; "
      "times: median of 3 runs" % (n, sys.getrecursionlimit()))
print("%7s %12s %7s %8s %12s %7s %8s %10s" % ("k", "random:", "depth", "ms", "3way:", "depth", "ms", "sorted ms"))
print("%7s %12s %7s %8s %12s" % ("", "compares", "", "", "compares"))
r = Rng(45)
for k in (1, 2, 4, 16, 256, 4000):
    keys = [r.below(k) for _ in range(n)]
    tr, sr = run("random", keys)
    t3, s3 = run("3way", keys)
    ts, _ = run("sorted", keys)
    print("%7d %12.2f %7d %8.2f %12.2f %7d %8.2f %10.3f" % (k, sr.compares / n, sr.max_depth, 1e3 * tr,
                                                          s3.compares / n, s3.max_depth, 1e3 * t3, 1e3 * ts))
