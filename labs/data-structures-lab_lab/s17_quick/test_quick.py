"""test_quick.py: tests of quick.py (Session 17). The random tests use the same seeds as test_quick.c and must count
the same comparisons."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from quick import Stats, PIVOT_LAST, PIVOT_RANDOM, lomuto, quick_sort, partition3, quick_sort3  # noqa: E402

# Lomuto's partition: the example of Lecture 25
a, st = [2, 8, 7, 1, 3, 5, 6, 4], Stats()
check_eq((lomuto(a, 0, 8, st), a, st.compares), (3, [2, 1, 3, 4, 7, 5, 6, 8], 7), "lomuto: the lecture's example")
a, st = [5, 9, 1], Stats()
check_eq((lomuto(a, 1, 2, st), st.compares), (1, 0), "lomuto: a range of one key")

# three-way partition: the example of Lecture 26
a, st = [4, 7, 4, 2, 9, 4, 1, 7, 4, 3], Stats()
lt, gt = partition3(a, 0, 10, 4, st)
check_eq((lt, gt, st.compares), (3, 7, 17), "partition3: lt, gt and comparisons")
check(all(x < 4 for x in a[:3]) and all(x == 4 for x in a[3:7]) and all(x > 4 for x in a[7:]), "partition3: parts")

# sorted and reversed input with the last key as pivot: n(n-1)/2 comparisons and depth n
for s in (list(range(100)), list(range(99, -1, -1))):
    st = Stats()
    quick_sort(s, PIVOT_LAST, st)
    check_eq((s, st.compares, st.max_depth), (list(range(100)), 4950, 100), "quick_sort: last pivot, ordered input")

# no keys and one key
st, r = Stats(), Rng(1)
for x in ([], [7]):
    quick_sort(list(x), PIVOT_RANDOM, st, r)
    quick_sort(list(x), PIVOT_LAST, st)
    quick_sort3(list(x), st, r)
check_eq((st.compares, st.max_depth), (0, 1), "no keys and one key")

# 1000 random keys (seed 40): both sorts agree with sorted()
r = Rng(40)
k = [r.below(1000000) for _ in range(1000)]
b, st = list(k), Stats()
quick_sort(b, PIVOT_RANDOM, st, r)
check_eq((b == sorted(k), st.compares, st.max_depth), (True, 10352, 19), "quick_sort: random pivot")
b, st = list(k), Stats()
quick_sort3(b, st, r)
check_eq((b == sorted(k), st.compares, st.max_depth), (True, 16395, 7), "quick_sort3: random keys")

# 1000 keys from 0 to 9 (seed 41): three-way partitioning
r = Rng(41)
k = [r.below(10) for _ in range(1000)]
b, st = list(k), Stats()
quick_sort3(b, st, r)
check_eq((b == sorted(k), st.compares, st.max_depth), (True, 5294, 3), "quick_sort3: ten distinct keys")
b, st = list(k), Stats()
quick_sort(b, PIVOT_RANDOM, st, r)
check_eq((b == sorted(k), st.compares), (True, 53253), "quick_sort: ten distinct keys")

# 500 short arrays of small keys (seed 42), against sorted()
r, bad, total = Rng(42), 0, 0
for t in range(500):
    n = r.below(31)
    m = 1 + r.below(6)
    k = [r.below(m) for _ in range(n)]
    b, st = list(k), Stats()
    quick_sort(b, PIVOT_RANDOM if t % 2 else PIVOT_LAST, st, r)
    bad += b != sorted(k)
    total += st.compares
    b, st = list(k), Stats()
    quick_sort3(b, st, r)
    bad += b != sorted(k)
    total += st.compares
check_eq((bad, total), (0, 66311), "500 short arrays")
report("test_quick.py")
