"""test_mom.py: tests of mom.py, the median of medians (Session 19, an extension). It uses no random pivots, so the
comparisons depend only on the keys; test_mom.c makes the same keys and must count the same comparisons."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from qselect import Counter  # noqa: E402
from mom import mom_select  # noqa: E402


def split_at(a, k):
    return all(y <= a[k] for y in a[:k]) and all(y >= a[k] for y in a[k + 1:])


# the 11 keys of Lecture 28, every rank
A = [12, 3, 17, 8, 34, 25, 1, 9, 20, 15, 6]
S = sorted(A)
c, ok = Counter(), True
for k in range(11):
    b = list(A)
    ok = ok and mom_select(b, 0, 11, k, c) == S[k] and split_at(b, k)
check(ok, "mom_select: the lecture's keys, every rank")
check_eq(c.compares, 459, "mom_select: comparisons, the lecture's keys")

# 1000 random keys (seed 58) and 1000 keys from 0 to 9 (seed 59), against sorted()
r = Rng(58)
k1 = [r.below(1000000) for _ in range(1000)]
s1, c, ok = sorted(k1), Counter(), True
for k in (0, 1, 250, 500, 998, 999):
    b = list(k1)
    ok = ok and mom_select(b, 0, 1000, k, c) == s1[k] and split_at(b, k)
check(ok, "mom_select: 1000 random keys")
check_eq(c.compares, 54919, "mom_select: comparisons, 1000 random keys")
r = Rng(59)
k1 = [r.below(10) for _ in range(1000)]
s1, c, ok = sorted(k1), Counter(), True
for k in (0, 99, 500, 999):
    b = list(k1)
    ok = ok and mom_select(b, 0, 1000, k, c) == s1[k]
check(ok, "mom_select: keys 0 to 9")
check_eq(c.compares, 21803, "mom_select: comparisons, keys 0 to 9")

# the median of 1000 equal keys, of 0 .. 999 and of 999 .. 0
for name, b, key, want in (("equal keys", [5] * 1000, 5, 3495), ("0 .. 999", list(range(1000)), 500, 7792),
                           ("999 .. 0", list(range(999, -1, -1)), 500, 8843)):
    c = Counter()
    check_eq((mom_select(b, 0, 1000, 500, c), c.compares), (key, want), "median of " + name)

# 500 short arrays (seed 60), half of them with small keys, one rank each, against sorted()
r, bad, total = Rng(60), 0, 0
for t in range(500):
    n = 1 + r.below(40)
    m = 1 + r.below(8) if t % 2 else 1000
    k1 = [r.below(m) for _ in range(n)]
    k = r.below(n)
    b, c = list(k1), Counter()
    bad += mom_select(b, 0, n, k, c) != sorted(k1)[k] or not split_at(b, k)
    total += c.compares
check_eq((bad, total), (0, 54749), "500 short arrays: wrong answers and comparisons")
report("test_mom")
