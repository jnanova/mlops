"""test_stats.py: tests of stats.py (Session 1)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check_eq, raises, report  # noqa: E402
from stats import total, max_of, count_above, median_of  # noqa: E402

v = [7, -3, 12, 5, 12, 0, -8]
check_eq(total(v), 25, "total(v)")
check_eq(total([]), 0, "total([])")
check_eq(max_of(v), 12, "max_of(v)")
check_eq(max_of([7]), 7, "max_of([7])")
check_eq(max_of([-5, -9, -2]), -2, "max_of of negative numbers")
raises(ValueError, max_of, [])
check_eq(count_above(v, 5), 3, "count_above(v, 5)")
check_eq(median_of(v), 5, "median_of(v)")
check_eq(v, [7, -3, 12, 5, 12, 0, -8], "v after median_of")
check_eq(total([2000000] * 1000000), 2 * 10 ** 12, "a big total")
report("test_stats.py")
