"""test_avl.py: tests of avl.py (Session 13, extension). The random test uses the same seed as test_avl.c and must
make the same rotations."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from avl import Avl, avl_insert, avl_contains, avl_height, avl_check  # noqa: E402

t = Avl()
check_eq(avl_height(t), -1, "height of an empty tree")
for k in (10, 20, 30, 40, 50, 25, 5, 4, 7):        # the insertions of the animation of Lecture 19
    check(avl_insert(t, k), "insert %d" % k)
check(not avl_insert(t, 25), "no duplicates")
check(avl_check(t), "balanced and in order")
check_eq((t.n, avl_height(t), t.root.key, t.rotations), (9, 3, 30, 7), "n, height, root and rotations")
check(avl_contains(t, 7) and not avl_contains(t, 8), "contains")

t = Avl()
for k in range(1, 1024):                            # increasing keys: a path for a plain tree
    avl_insert(t, k)
check(avl_check(t), "balanced after increasing keys")
check_eq((avl_height(t), t.rotations), (9, 1013), "1023 keys: a perfect tree")

# 5000 random keys in 0 .. 9999 (seed 21)
t, r, present, bad = Avl(), Rng(21), set(), 0
for s in range(5000):
    k = r.below(10000)
    bad += avl_insert(t, k) != (k not in present)
    present.add(k)
bad += sum(avl_contains(t, k) != (k in present) for k in range(10000))
check_eq(bad, 0, "the same keys as a set")
check(avl_check(t), "balanced and in order")
check(avl_height(t) <= 1.4405 * math.log2(t.n + 2) - 0.3277, "the height bound")
check_eq((t.n, t.rotations), (3959, 2739), "keys and rotations (the same as test_avl.c)")
report("test_avl.py")
