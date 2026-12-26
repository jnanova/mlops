"""test_bsearch.py: tests of bsearch.py (Session 3): against the bisect module of the standard library."""
import bisect
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
import bsearch  # noqa: E402
from bsearch import lower_bound, upper_bound, count_equal, contains  # noqa: E402

a = [2, 3, 3, 3, 7, 9]
check_eq(lower_bound(a, 3), 1, "lower_bound(a, 3)")
check_eq(upper_bound(a, 3), 4, "upper_bound(a, 3)")
check_eq(count_equal(a, 3), 3, "count_equal(a, 3)")
check_eq(lower_bound(a, 10), 6, "lower_bound(a, 10)")
check_eq(lower_bound([], 5), 0, "lower_bound([], 5)")
check(contains(a, 9) and not contains(a, 8) and not contains(a, 10), "contains")

r = Rng(3)
bad = 0
for trial in range(2000):
    b = sorted(r.below(20) for _ in range(r.below(40)))
    for x in range(-1, 22):
        bad += lower_bound(b, x) != bisect.bisect_left(b, x)
        bad += upper_bound(b, x) != bisect.bisect_right(b, x)
        bad += contains(b, x) != (x in b)
check_eq(bad, 0, "disagreements with bisect")

big = list(range(0, 2_000_000, 2))
bsearch.probes = 0
check_eq(lower_bound(big, 777777), 388889, "lower_bound(big, 777777)")
check(bsearch.probes <= 20, "at most 20 probes for 10^6 elements")
report("test_bsearch.py")
