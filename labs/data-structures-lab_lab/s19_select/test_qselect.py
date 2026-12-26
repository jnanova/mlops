"""test_qselect.py: tests of qselect.py (Session 19). The random tests use the same seeds as test_qselect.c and must
count the same comparisons."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from qselect import Counter, quickselect, quickselect3, pct_rank, percentiles  # noqa: E402


def split_at(a, k):
    """a[:k] <= a[k] <= a[k+1:]: what quickselect promises besides the key"""
    return all(y <= a[k] for y in a[:k]) and all(y >= a[k] for y in a[k + 1:])


# the nearest-rank rule
check_eq([pct_rank(b, n) for b, n in ((5000, 200000), (9900, 200000), (9990, 200000), (0, 5), (10000, 5), (5000, 1),
                                      (2500, 10), (9000, 10))],
         [99999, 197999, 199799, 0, 4, 0, 2, 8], "pct_rank")

# the 11 keys of Lecture 28, every rank (pivots from seed 54)
A = [12, 3, 17, 8, 34, 25, 1, 9, 20, 15, 6]
S = sorted(A)
r, c, ok = Rng(54), Counter(), True
for k in range(11):
    b = list(A)
    ok = ok and quickselect(b, k, c, r) == S[k] and split_at(b, k)
check(ok, "quickselect: the lecture's keys, every rank")
check_eq(c.compares, 203, "quickselect: comparisons, the lecture's keys")

# 1000 random keys (seed 55): six ranks, against sorted()
r = Rng(55)
k1 = [r.below(1000000) for _ in range(1000)]
s1, c, ok = sorted(k1), Counter(), True
for k in (0, 1, 250, 500, 998, 999):
    b = list(k1)
    ok = ok and quickselect(b, k, c, r) == s1[k] and split_at(b, k)
check(ok, "quickselect: 1000 random keys")
check_eq(c.compares, 14294, "quickselect: comparisons, 1000 random keys")

# 1000 keys from 0 to 9 (seed 56): many equal keys
r = Rng(56)
k1 = [r.below(10) for _ in range(1000)]
s1, c, ok = sorted(k1), Counter(), True
for k in (0, 99, 500, 999):
    b = list(k1)
    ok = ok and quickselect(b, k, c, r) == s1[k]
check(ok, "quickselect: keys 0 to 9")
check_eq(c.compares, 15917, "quickselect: comparisons, keys 0 to 9")
c, ok = Counter(), True
for k in (0, 99, 500, 999):                             # the same ranks with three-way partitioning
    b = list(k1)
    ok = ok and quickselect3(b, k, c, r) == s1[k] and split_at(b, k)
check(ok, "quickselect3: keys 0 to 9")
check_eq(c.compares, 8607, "quickselect3: comparisons, keys 0 to 9")

# the median of 1000 equal keys: Lomuto's partition moves the pivot only one place a time, three-way is done in one
# pass
b, c, c3 = [5] * 1000, Counter(), Counter()
check_eq((quickselect(b, 500, c, r), c.compares), (5, 374750), "quickselect: 1000 equal keys")
check_eq((quickselect3(b, 500, c3, r), c3.compares), (5, 2000), "quickselect3: 1000 equal keys")

# percentiles of 1 .. 1000 in a random order (seed 57); x must not change
r = Rng(57)
x = list(range(1, 1001))
r.shuffle(x)
x0, c = list(x), Counter()
check_eq(percentiles(x, [5000, 9000, 9900, 9990], c, r), [500, 900, 990, 999], "percentiles of 1 .. 1000")
check_eq(x, x0, "percentiles: x unchanged")
check_eq(c.compares, 10184, "percentiles: comparisons")

# one key: every percentile is that key, with no comparison
c = Counter()
check_eq((percentiles([7], [0, 5000, 9990, 10000], c, r), c.compares), ([7, 7, 7, 7], 0), "percentiles of one key")

# 500 short arrays (seed 61), half of them with small keys, one rank each, against sorted()
r, bad, total = Rng(61), 0, 0
for t in range(500):
    n = 1 + r.below(40)
    m = 1 + r.below(8) if t % 2 else 1000
    k1 = [r.below(m) for _ in range(n)]
    k = r.below(n)
    b, c = list(k1), Counter()
    bad += quickselect(b, k, c, r) != sorted(k1)[k] or not split_at(b, k)
    total += c.compares
check_eq((bad, total), (0, 30336), "500 short arrays: wrong answers and comparisons")

# the same with three-way partitioning (seed 62)
r, bad, total = Rng(62), 0, 0
for t in range(500):
    n = 1 + r.below(40)
    m = 1 + r.below(8) if t % 2 else 1000
    k1 = [r.below(m) for _ in range(n)]
    k = r.below(n)
    b, c = list(k1), Counter()
    bad += quickselect3(b, k, c, r) != sorted(k1)[k] or not split_at(b, k)
    total += c.compares
check_eq((bad, total), (0, 32045), "500 short arrays, three-way: wrong answers and comparisons")
report("test_qselect")
