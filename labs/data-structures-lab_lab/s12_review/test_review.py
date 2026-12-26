"""test_review.py: tests of review.py (Session 12). The random tests use the same seeds as test_review.c, and must
give the same totals."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, raises, report  # noqa: E402
from rng import Rng  # noqa: E402
from review import (MinStack, ms_push, ms_pop, ms_min, two_sum, list_from, list_to, remove_kth_from_end,  # noqa: E402
                    TSQueue, tq_join, tq_leave, tq_size)

# ---- 12A
s = MinStack()
raises(IndexError, ms_min, s)
raises(IndexError, ms_pop, s)
ins, mins = [5, 3, 7, 3, 1, 8], [5, 3, 3, 3, 1, 1]
got = []
for x in ins:
    ms_push(s, x)
    got.append(ms_min(s))
check_eq(got, mins, "minimum after each push")
got = []
for k in range(5, 0, -1):
    check_eq(ms_pop(s), ins[k], "popped value")
    got.append(ms_min(s))
check_eq(got, mins[4::-1], "minimum after each pop")

# 20000 random pushes and pops, the minimum checked against min() of the values (seed 12)
s, ref, r, total, bad = MinStack(), [], Rng(12), 0, 0
for t in range(20000):
    if not ref or r.below(3) != 0:
        x = r.below(1000000) - 500000
        ms_push(s, x)
        ref.append(x)
    else:
        bad += ms_pop(s) != ref.pop()
    if ref:
        bad += ms_min(s) != min(ref)
        total += ms_min(s)
check_eq((bad, len(s.val), total), (0, len(ref), -9965658510), "random test (the same total as test_review.c)")


# ---- 12B
def slow_pair(a, target):
    for j in range(1, len(a)):
        for i in range(j):
            if a[i] + a[j] == target:
                return i, j
    return None


check_eq(two_sum([2, 7, 11, 15], 9), (0, 1), "two_sum([2, 7, 11, 15], 9)")
check_eq(two_sum([3, 2, 4], 6), (1, 2), "two_sum([3, 2, 4], 6): a value cannot pair with itself")
check_eq(two_sum([3, 3], 6), (0, 1), "two_sum([3, 3], 6)")
check_eq(two_sum([-3, 4, 3, 90], 0), (0, 2), "two_sum([-3, 4, 3, 90], 0)")
check_eq(two_sum([1, 5, 1, 5], 6), (0, 1), "two_sum([1, 5, 1, 5], 6)")
check_eq(two_sum([1, 5, 1, 5], 2), (0, 2), "two_sum([1, 5, 1, 5], 2)")
check_eq(two_sum([2, 7, 11, 15], 100), None, "no pair")
check_eq(two_sum([], 9), None, "empty array")
check_eq(two_sum([2], 4), None, "one value")

# 300 random arrays of 1 to 40 values in -25 .. 24, against trying every pair (seed 13)
r, bad, found = Rng(13), 0, 0
for t in range(300):
    n = 1 + r.below(40)
    a = [r.below(50) - 25 for _ in range(n)]
    target = r.below(60) - 30
    p = two_sum(a, target)
    bad += p != slow_pair(a, target)
    found += p is not None
check_eq((bad, found), (0, 224), "random test (the same count as test_review.c)")

# ---- 12C
h = list_from([10, 20, 30, 40, 50])
h = remove_kth_from_end(h, 2)
check_eq(list_to(h), [10, 20, 30, 50], "after removing the 2nd from the end")
h = remove_kth_from_end(h, 4)
check_eq(list_to(h), [20, 30, 50], "after removing the head")
h = remove_kth_from_end(h, 1)
raises(IndexError, remove_kth_from_end, h, 3)
raises(IndexError, remove_kth_from_end, h, 0)
check_eq(list_to(h), [20, 30], "unchanged after the errors")
h = remove_kth_from_end(remove_kth_from_end(h, 2), 1)
check(h is None, "the last node removed: the list is empty")
raises(IndexError, remove_kth_from_end, h, 1)

# 200 random lists of 0 to 11 nodes and k from 0 to n + 1, against removal from a list (seed 14)
r, bad, removed = Rng(14), 0, 0
for t in range(200):
    n = r.below(12)
    b = [10 * q for q in range(n)]
    k = r.below(n + 2)
    h = list_from(b)
    try:
        h = remove_kth_from_end(h, k)
        ok = True
    except IndexError:
        ok = False
    want = b if (k == 0 or k > n) else b[:n - k] + b[n - k + 1:]
    bad += ok != (1 <= k <= n) or list_to(h) != want
    removed += ok
check_eq((bad, removed), (0, 133), "random test (the same count as test_review.c)")

# ---- 12D
q = TSQueue()
raises(IndexError, tq_leave, q)
for v in (1, 2, 3):
    tq_join(q, v)
check_eq(tq_leave(q), 1, "first in, first out")
tq_join(q, 4)
check_eq([tq_leave(q) for _ in range(3)], [2, 3, 4], "the rest in order")
raises(IndexError, tq_leave, q)
check_eq((q.moves, q.max_moves), (4, 3), "1, 2, 3 moved together, then 4")

# 100000 random joins (60%) and leaves, against a list read from the front (seed 15)
q, ref, head, joins, bad, r = TSQueue(), [], 0, 0, 0, Rng(15)
for t in range(100000):
    if len(ref) == head or r.below(10) < 6:
        tq_join(q, t)
        ref.append(t)
        joins += 1
    else:
        bad += tq_leave(q) != ref[head]
        head += 1
    bad += tq_size(q) != len(ref) - head
check_eq(bad, 0, "random test against the list")
check(q.moves <= joins, "each value is moved at most once")
check_eq((joins, q.moves, q.max_moves), (60143, 58680, 19864), "joins, moves and most moves (as test_review.c)")
report("test_review.py")
