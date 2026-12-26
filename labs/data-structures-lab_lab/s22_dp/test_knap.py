"""test_knap.py: tests of knap.py (Session 22). The random tests use the same seeds as test_knap.c and must find the
same totals."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from knap import knap_table, knap_items, knap_value, knap_brute  # noqa: E402


def valid(wt, v, out, W, value):
    """The items out are in decreasing order, weigh at most W and are worth value."""
    return (all(out[i] < out[i - 1] for i in range(1, len(out))) and sum(wt[i] for i in out) <= W
            and sum(v[i] for i in out) == value)


# the four items of Lecture 35 (weights 1, 3, 4, 5, values 1, 4, 5, 7) and a capacity of 7: the best value is 9,
# with the items of weights 3 and 4
w1, v1 = [1, 3, 4, 5], [1, 4, 5, 7]
K = knap_table(w1, v1, 7)
check_eq((K[4][7], K[1][7], knap_items(K, w1, 7), knap_value(w1, v1, 7)), (9, 1, [2, 1], 9), "the lecture's items")

# the items of CLRS (10 kg worth 60, 20 kg worth 100, 30 kg worth 120): 180 for 40 kg, with the first and third;
# 220 for 50 kg, with the second and third
w2, v2 = [10, 20, 30], [60, 100, 120]
check_eq((knap_table(w2, v2, 40)[3][40], knap_value(w2, v2, 50), knap_brute(w2, v2, 50)), (180, 220, 220), "CLRS")

# a capacity of 0; an item heavier than the knapsack; no items
K = knap_table(w1, v1, 0)
check_eq((K[4][0], knap_items(K, w1, 0)), (0, []), "capacity 0")
check_eq((knap_table([9], [100], 8)[1][8], knap_table([], [], 8)[0][8]), (0, 0), "a heavy item; no items")

# 200 random sets of 1 to 12 items (seed 86) with capacities up to 40: the table, the one row and the search of all
# sets agree, and the items traced back are a best set
r, bad, total = Rng(86), 0, 0
for t in range(200):
    n, W = 1 + r.below(12), r.below(41)
    wt, v = [], []
    for i in range(n):
        wt.append(1 + r.below(15))
        v.append(r.below(50))
    K = knap_table(wt, v, W)
    best = K[n][W]
    out = knap_items(K, wt, W)
    if best != knap_brute(wt, v, W) or best != knap_value(wt, v, W) or not valid(wt, v, out, W, best):
        bad += 1
    total += best + len(out)
check_eq((bad, total), (0, 18503), "200 random sets")
report("test_knap")
