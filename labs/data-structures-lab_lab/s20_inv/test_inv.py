"""test_inv.py: tests of inv.py (Session 20). The random tests use the same seeds as test_inv.c and must find the
same counts; insertion sort of Session 2 (isort.py) checks them in another way, since it makes one shift for each
inversion."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s02_isort"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from isort import isort  # noqa: E402
from inv import inv_brute, merge_count, sort_count, kendall_tau  # noqa: E402

# the example of Lecture 30, and its two halves, sorted, with their 9 split inversions
a = [3, 7, 1, 8, 2, 6, 5, 4]
check_eq((inv_brute(a), sort_count(a)), (14, ([1, 2, 3, 4, 5, 6, 7, 8], 14)), "the lecture's example")
check_eq(merge_count([1, 3, 7, 8], [2, 4, 5, 6]), ([1, 2, 3, 4, 5, 6, 7, 8], 9), "merge_count of its halves")

# no keys, one key, equal keys, increasing and decreasing keys
check_eq([sort_count(x)[1] for x in ([], [4], [5, 5, 5], list(range(100)), list(range(99, -1, -1)))],
         [0, 0, 0, 0, 4950], "sort_count: small cases")
check_eq((inv_brute([5, 5, 5]), inv_brute(list(range(99, -1, -1)))), (0, 4950), "inv_brute: small cases")

# 1000 random keys (seed 70): the two counts agree, and insertion sort shifts the keys once for each inversion
r = Rng(70)
k = [r.below(1000000) for _ in range(1000)]
c = list(k)
moves = isort(c)[1]
check_eq((inv_brute(k), moves - 999), (242347, 242347), "1000 random keys: inv_brute and insertion sort")
check_eq(sort_count(k), (c, 242347), "1000 random keys: sort_count")

# 1000 keys from 0 to 9 (seed 71): many equal keys
r = Rng(71)
k = [r.below(10) for _ in range(1000)]
check_eq((inv_brute(k), sort_count(k)[1]), (228532, 228532), "keys 0 to 9")

# 500 short arrays (seed 72), half of them with small keys
r, bad, total = Rng(72), 0, 0
for t in range(500):
    n = r.below(41)
    m = 1 + r.below(8) if t % 2 else 1000
    k = [r.below(m) for _ in range(n)]
    s, y = sort_count(k)
    bad += inv_brute(k) != y or s != sorted(k)
    total += y
check_eq((bad, total), (0, 59029), "500 short arrays")

# Kendall's tau: the six items of the figure of Lecture 30, the same and opposite orders
check(abs(kendall_tau([0, 1, 2, 3, 4, 5], [1, 0, 3, 5, 2, 4]) - (1 - 16 / 30)) < 1e-12, "tau of the lecture's figure")
check_eq((kendall_tau(list("abcdef"), list("abcdef")), kendall_tau(list("abcdef"), list("fedcba"))), (1, -1),
         "tau of the same and of opposite orders")

# two random orders of 1000 items (seed 74): 242 679 pairs disagree
r = Rng(74)
b, c = list(range(1000)), list(range(1000))
r.shuffle(b)
r.shuffle(c)
check(abs(kendall_tau(b, c) - (1 - 4 * 242679 / (1000 * 999))) < 1e-12, "tau of two random orders")
report("test_inv")
