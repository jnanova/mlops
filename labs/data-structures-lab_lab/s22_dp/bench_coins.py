"""bench_coins.py: making change measured in Python (Session 22), as bench_coins.c with smaller sizes: the calls of
the plain recursion against the memo and the table, greedy against the table for five coin systems, and the table of
the coins of India for large amounts."""
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of  # noqa: E402
from coins import INF, Counter, coins_naive, coins_memo, coins_table, coins_trace, coins_greedy  # noqa: E402

d = [1, 3, 4]
coins_naive(d, 6, Counter()), coins_memo(d, 6, {}, Counter()), coins_table(d, 6)   # a step not written yet stops here
print("the fewest coins of 1, 3 and 4 for the amount a: the calls of the plain recursion\n"
      "(ratio: to the row before), of the memoised one, and the coins tried by the table")
print("%4s %7s %13s %7s %10s %11s %12s" % ("a", "fewest", "naive calls", "ratio", "naive ms", "memo calls",
                                          "table tries"))
prev = 0
for a in range(10, 31, 5):
    cnt = Counter()
    t0 = time.perf_counter()
    best = coins_naive(d, a, cnt)
    tn = time.perf_counter() - t0
    mc = Counter()
    coins_memo(d, a, {}, mc)
    tries = sum(1 for x in range(1, a + 1) for c in d if c <= x)
    print("%4d %7d %13d %7s %10.2f %11d %12d" % (a, best, cnt.calls, "%.2f" % (cnt.calls / prev) if prev else "-",
                                                 1e3 * tn, mc.calls, tries))
    prev = cnt.calls

print("\ngreedy (the largest coin that fits) against the table, for every amount below the\n"
      "sum of the two largest coins, which is enough to know (Kozen and Zaks, Lecture 31)")
systems = [("India", [1, 2, 5, 10, 20, 50, 100, 200, 500]), ("USA", [1, 5, 10, 25]), ("1 3 4", [1, 3, 4]),
           ("Britain to 1971", [1, 3, 6, 12, 24, 30]), ("1 7 10", [1, 7, 10])]
for name, c in systems:
    bound = c[-1] + c[-2]
    C, last = coins_table(c, bound)
    worse = [a for a in range(1, bound) if coins_greedy(c, a) > C[a]]
    line = "%-15s below %3d: greedy worse for %3d" % (name, bound, len(worse))
    if worse:
        line += ", first %d = %s (greedy %d coins)" % (worse[0], " + ".join(map(str, coins_trace(last, worse[0]))),
                                                      coins_greedy(c, worse[0]))
    print(line)
C, last = coins_table(systems[0][1], 1000)
p = coins_trace(last, 289)
print("India, 289 = %s (%d coins, read back from last)" % (" + ".join(map(str, p)), len(p)))

print("\nthe table of the coins of India for all amounts up to A; median of 5 runs")
print("%9s %10s %12s %10s" % ("A", "C[A]", "ms", "ns/amount"))
for A in (1000, 10000, 100000, 1000000):
    t = best_of(5, coins_table, systems[0][1], A)
    print("%9d %10d %12.3f %10.2f" % (A, coins_table(systems[0][1], A)[0][A], 1e3 * t, 1e9 * t / A))
print()
