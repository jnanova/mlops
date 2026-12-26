"""test_isort.py: tests of isort.py (Session 2)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from isort import isort, make_input  # noqa: E402

a = [5, 2, 4, 6, 1, 3]
check_eq(isort(a)[0], 12, "comparisons for 5 2 4 6 1 3")
check_eq(a, [1, 2, 3, 4, 5, 6], "sorted list")
check_eq(isort([]), (0, 0), "empty list")
check_eq(isort(make_input(1000, "s")), (999, 999), "sorted input")
check_eq(isort(make_input(1000, "r")), (499500, 500499), "reversed input")
x = make_input(1000, "x", 7)
check_eq(x[0], 374487, "first random number, seed 7")
y = sorted(x)
check_eq(isort(x)[0], 260096, "comparisons on random input, seed 7 (the same as in C)")
check(x == y, "random input sorted")
report("test_isort.py")
