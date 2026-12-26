"""test_lsort.py: tests of lsort.py (Session 18). The random tests use the same seeds as test_lsort.c."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from lsort import counting_sort, radix_sort  # noqa: E402

# counting sort: the example of Lecture 27, with val = the position, so that the order of equal keys shows
recs = [(k, i) for i, k in enumerate([2, 5, 3, 0, 2, 3, 0, 3])]
out = counting_sort(recs, 6)
check_eq(out, [(0, 3), (0, 6), (2, 0), (2, 4), (3, 2), (3, 5), (3, 7), (5, 1)], "counting_sort: the lecture's example")
check_eq(counting_sort([], 1), [], "counting_sort: no records")
check_eq(counting_sort([(0, 7), (0, 8), (0, 9)], 1), [(0, 7), (0, 8), (0, 9)], "counting_sort: one key value")

# 2000 random records (seed 50), keys 0..99: sorted by key, and stable
r = Rng(50)
recs = [(r.below(100), i) for i in range(2000)]
out = counting_sort(recs, 100)
check_eq(out, sorted(recs), "counting_sort: 2000 records")       # (key, position) pairs: sorted() gives the stable order
check_eq(sum(i * v for i, (_, v) in enumerate(out)), 2008770571, "counting_sort: the same as test_lsort.c")

# radix sort: small cases, then 5000 random 32-bit keys (seed 51) against sorted()
a = [0xC0FFEE, 7, 0xFFFFFFFF, 0, 256, 255, 0x01000000, 7]
check_eq(radix_sort(a), sorted(a), "radix_sort: small keys and large ones")
check_eq(radix_sort([]), [], "radix_sort: no keys")
r = Rng(51)
b = [r.next() >> 32 for _ in range(5000)]
s = radix_sort(b)
check_eq(s, sorted(b), "radix_sort: 5000 random keys")
check_eq(s[2500], 2162963103, "radix_sort: the same median as test_lsort.c")
report("test_lsort.py")
