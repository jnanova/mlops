"""test_bst.py: tests of bst.py (Session 13). The random test uses the same seed as test_bst.c and must count the
same comparisons."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from bst import Bst, bst_insert, bst_contains, bst_inorder, bst_range, bst_delete, bst_height  # noqa: E402

t = Bst()
check_eq(bst_height(t), -1, "height of an empty tree")
for k in (8, 3, 10, 1, 6, 14, 4, 7, 13):
    check(bst_insert(t, k), "insert %d" % k)
check(not bst_insert(t, 6), "no duplicates")
check_eq((t.n, bst_height(t)), (9, 3), "n and height")
check_eq(bst_inorder(t), [1, 3, 4, 6, 7, 8, 10, 13, 14], "in order")
check_eq(bst_inorder(Bst()), [], "in order, an empty tree")
check_eq((bst_contains(t, 7), bst_contains(t, 5)), (True, False), "contains 7 and 5")
check_eq(bst_range(t, 4, 10), [4, 6, 7, 8, 10], "range 4 .. 10")
check_eq(bst_range(t, 15, 20), [], "range 15 .. 20")
check(not bst_delete(t, 5), "delete a missing key")
check(bst_delete(t, 13) and bst_delete(t, 10), "delete a leaf and a node with one child")
check(bst_delete(t, 3), "delete a node with two children")
check_eq((t.root.left.key, t.root.left.left.key, t.root.left.right.key), (4, 1, 6), "its successor 4 took its place")
check(bst_delete(t, 8), "delete the root")
check_eq((t.root.key, t.root.right), (14, None), "14 took its place")
check_eq(bst_inorder(t), [1, 4, 6, 7, 14], "in order after the deletions")

# 3000 random inserts, deletes and searches of keys 0 .. 199 against a set (seed 20)
t, r, present, bad = Bst(), Rng(20), set(), 0
for s in range(3000):
    k = r.below(200)
    op = r.below(3)
    if op == 0:
        bad += bst_insert(t, k) != (k not in present)
        present.add(k)
    elif op == 1:
        bad += bst_delete(t, k) != (k in present)
        present.discard(k)
    else:
        bad += bst_contains(t, k) != (k in present)
    if s % 100 == 99:
        bad += bst_inorder(t) != sorted(present)
        lo = r.below(200)
        hi = lo + r.below(50)
        bad += bst_range(t, lo, hi) != sorted(x for x in present if lo <= x <= hi)
check_eq((bad, t.compares, t.visits), (0, 21648, 473), "random test (the same counts as test_bst.c)")

# keys inserted in increasing order make a path
t = Bst()
for k in range(1000):
    bst_insert(t, k)
check_eq((bst_height(t), t.compares), (999, 499500), "height and comparisons of a sorted insertion")
report("test_bst.py")
