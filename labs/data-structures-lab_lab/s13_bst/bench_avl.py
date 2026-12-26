"""bench_avl.py: AVL trees measured in Python (Session 13, extension), as bench_avl.c, with smaller sizes."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from avl import Avl, avl_insert, avl_height, avl_check  # noqa: E402


def build(keys):
    t = Avl()
    for k in keys:
        avl_insert(t, k)
    return t


t = build(range(1000))                  # without rebalance (step 13.16) the runs below would take hours
if not avl_check(t) or avl_height(t) > 20:
    print("the AVL tree is not balanced: write steps 13.14 to 13.16 first")
    sys.exit(0)
print("AVL trees: height against the bound 1.44 log2(n + 2) - 0.33, median of 3 builds")
print("%-11s %9s %7s %8s %7s %15s %11s" % ("order", "n", "height", "log2 n", "bound", "rotations a key", "insert ns"))
for order in ("increasing", "random"):
    n = 1000
    while n <= 100000:
        keys = list(range(n))
        if order == "random":
            Rng(22).shuffle(keys)
        tb = best_of(3, build, keys)
        t = build(keys)
        print("%-11s %9d %7d %8.1f %7.1f %15.3f %11.1f" % (order, n, avl_height(t), math.log2(n),
                                                          1.4405 * math.log2(n + 2) - 0.3277, t.rotations / n,
                                                          1e9 * tb / n))
        n *= 10
