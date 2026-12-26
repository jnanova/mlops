"""bench_review.py: three of the practice tasks used and measured in Python (Session 24), as bench_review.c with
smaller sizes: the running median of data/latencies.txt by two heaps and by a sorted list (bisect.insort), the busy
periods of a GPU server from data/jobs.txt, and the longest increasing subsequence of random orders and of the two
rankings of data/rankings.txt."""
import bisect
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from review import RunMedian, rm_add, rm_median, merge_intervals, lis  # noqa: E402

DATA = os.path.join(HERE, "..", "data")
with open(os.path.join(DATA, "latencies.txt")) as f:
    LAT = [int(x) for x in f]
rm_add(RunMedian(), 1)                          # a step not written yet stops the benchmark here


def by_heaps(n):
    m = RunMedian()
    for x in LAT[:n]:
        rm_add(m, x)
    return rm_median(m)


def by_sorted_list(n):
    s = []
    for x in LAT[:n]:
        bisect.insort(s, x)                     # a binary search, then list.insert: a memmove inside the list
    return s[(n - 1) // 2]


by_heaps(len(LAT))                              # one run to warm up, not timed
print("the running median of the first n times of ../data/latencies.txt (microseconds):\n"
      "two heaps (heapq) against a sorted list (bisect.insort); median of 3 runs")
print("%8s %10s %8s %16s %8s %10s" % ("n", "heaps ms", "ns/add", "sorted list ms", "ns/add", "median"))
n = 6250
while n <= len(LAT):
    th = best_of(3, by_heaps, n)
    med = by_heaps(n)
    t1 = t2 = "-"
    if n <= 100000:                             # the sorted list only up to 100000, as in C
        ts = best_of(3, by_sorted_list, n)
        if by_sorted_list(n) != med:
            print("the two methods disagree at n = %d" % n)
        t1, t2 = "%.2f" % (1e3 * ts), "%.1f" % (1e9 * ts / n)
    print("%8d %10.2f %8.1f %16s %8s %10d" % (n, 1e3 * th, 1e9 * th / n, t1, t2, med))
    n *= 2
m = RunMedian()
for x in LAT:
    rm_add(m, x)
print("all %d: %d values in lo and %d in hi; %d moves between the heaps" % (len(LAT), len(m.lo), len(m.hi),
                                                                            m.moves))

with open(os.path.join(DATA, "jobs.txt")) as f:
    jobs = [(int(s), int(e)) for _, s, e in (line.split() for line in f)]


def hm(sec):
    return "%d:%02d" % (sec // 3600, sec % 3600 // 60)


iv = merge_intervals(jobs)
print("\n../data/jobs.txt: %d jobs on one GPU server, %.1f hours of work in all;\n"
      "the server was busy (one job or more running) in %d periods:" % (len(jobs), sum(e - s for s, e in jobs) / 3600,
                                                                        len(iv)))
for i in range(0, len(iv), 6):
    print("".join("  %5s-%5s" % (hm(s), hm(e)) for s, e in iv[i:i + 6]))
busy = sum(e - s for s, e in iv)
gap, k = max((iv[i + 1][0] - iv[i][1], i) for i in range(len(iv) - 1))
print("busy %.2f hours of the 24 (%.1f%%); the longest idle gap: %d minutes, %s to %s"
      % (busy / 3600, 100 * busy / 86400, gap // 60, hm(iv[k][1]), hm(iv[k + 1][0])))

print("\nthe longest increasing subsequence of a random order of 0 .. n-1 (seed 245):\n"
      "its length against 2 sqrt(n) and 2 sqrt(n) - 1.77 n^(1/6); times: median of 5 runs")
print("%7s %10s %7s %7s %10s %22s" % ("n", "ms", "ratio", "length", "2 sqrt(n)", "2 sqrt(n) - 1.77 n^(1/6)"))
prev = 0
for n in (500, 1000, 2000, 4000):
    p = list(range(n))
    r = Rng(245)
    for i in range(n - 1, 0, -1):               # Fisher-Yates, as in C
        j = r.below(i + 1)
        p[i], p[j] = p[j], p[i]
    t = best_of(5, lis, p)
    print("%7d %10.2f %7s %7d %10.1f %22.1f" % (n, 1e3 * t, "%.2f" % (t / prev) if prev else "-", len(lis(p)),
                                               2 * math.sqrt(n), 2 * math.sqrt(n) - 1.77 * n ** (1 / 6)))
    prev = t

with open(os.path.join(DATA, "rankings.txt")) as f:
    a, b = (line.split() for line in f)
place = {x: j for j, x in enumerate(b)}         # the place of each item in B's ranking
s = lis([place[x] for x in a])
print("\n../data/rankings.txt: the largest set of items that A and B rank in the same order\n"
      "has %d of the 200 items; its first five: %s" % (len(s), " ".join(b[j] for j in s[:5])))
