"""test_msort.py: tests of msort.py (Session 4)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from msort import merge, msort  # noqa: E402

st = {"comparisons": 0, "max_depth": 0}
check_eq(merge([1, 4, 9], [2, 3, 10, 11], st), [1, 2, 3, 4, 9, 10, 11], "merge")
a = [5, 2, 4, 7, 1, 3, 2, 6]
st = {"comparisons": 0, "max_depth": 0}
check_eq(msort(a, st), [1, 2, 2, 3, 4, 5, 6, 7], "msort of 8 numbers")
check_eq(a, [5, 2, 4, 7, 1, 3, 2, 6], "msort does not change its argument")
check_eq(st["max_depth"], 4, "depth for 8 numbers")
check_eq(msort([]), [], "empty list")
pairs = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]
check_eq(msort(pairs), sorted(pairs), "tuples")
r = Rng(4)
bad = 0
for t in range(300):
    b = [r.below(50) for _ in range(r.below(300))]
    bad += msort(b) != sorted(b)
check_eq(bad, 0, "disagreements with sorted()")
r = Rng(9)
big = [r.below(1000000) for _ in range(100000)]
st = {"comparisons": 0, "max_depth": 0}
check(msort(big, st) == sorted(big), "100000 numbers sorted")
check_eq(st["max_depth"], 18, "depth for 100000 numbers")
check_eq(st["comparisons"], 1536469, "comparisons (the same as msort.c)")
report("test_msort.py")
