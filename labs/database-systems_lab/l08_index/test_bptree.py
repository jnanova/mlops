"""Tests of Lab 8, part 1: bptree.py, against a sorted list and the rules of a B+ tree. Run: make test."""
import bisect
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from bptree import BPlusTree, Node  # noqa: E402


def valid(t):
    """The rules: keys sorted, at most order per node, inner nodes have one child more than keys, every key in the
    right range, all leaves at one depth, the leaf chain visits the leaves left to right."""
    depths, leaves = set(), []

    def walk(nd, lo, hi, d):
        ok = nd.keys == sorted(set(nd.keys)) and len(nd.keys) <= t.order
        ok &= all((lo is None or k >= lo) and (hi is None or k < hi) for k in nd.keys)
        if nd.leaf:
            depths.add(d)
            leaves.append(nd)
            return ok and len(nd.kids) == len(nd.keys)
        ok &= len(nd.kids) == len(nd.keys) + 1 and len(nd.keys) >= 1
        bounds = [lo] + nd.keys + [hi]
        return ok and all(walk(c, bounds[i], bounds[i + 1], d + 1) for i, c in enumerate(nd.kids))
    ok = walk(t.root, None, None, 0) and len(depths) == 1
    chain, nd = [], leaves[0]
    while nd is not None:
        chain.append(nd)
        nd = nd.next
    return ok and chain == leaves


# 8.1: a tree built by hand
a, b, c = Node(True), Node(True), Node(True)
a.keys, a.kids, b.keys, b.kids, c.keys, c.kids = [1, 3], [["r1"], ["r3"]], [5, 7], [["r5"], ["r7"]], [9], [["r9"]]
a.next, b.next = b, c
root = Node(False)
root.keys, root.kids = [5, 9], [a, b, c]
t = BPlusTree(3)
t.root = root
check_eq([t.find_leaf(k) is leaf for k, leaf in [(0, a), (3, a), (4, a), (5, b), (8, b), (9, c), (99, c)]], [True] * 7,
         "find_leaf: a key equal to a separator goes right")
check_eq((t.search(7), t.search(6)), (["r7"], []), "search")

# 8.2
leaf = Node(True)
leaf.keys, leaf.kids = [1, 2, 3, 4], [[1], [2], [3], [4]]
sep, right = BPlusTree(3).split(leaf)
check_eq((sep, leaf.keys, right.keys, leaf.next is right), (3, [1, 2], [3, 4], True), "a leaf: 3 is copied up")
inner = Node(False)
inner.keys, inner.kids = [10, 20, 30, 40], list("abcde")
sep, right = BPlusTree(3).split(inner)
check_eq((sep, inner.keys, inner.kids, right.keys, right.kids), (30, [10, 20], list("abc"), [40], list("de")),
         "an inner node: 30 is pushed up")

# 8.3, 8.4
rng = random.Random(402)
for order in (3, 4, 5, 8):
    t = BPlusTree(order)
    ref = []
    for i in range(2000):
        k = rng.randint(0, 700)
        t.insert(k, i)
        bisect.insort(ref, (k, i))
    check(valid(t), "order %d: 2000 inserts keep every rule of a B+ tree" % order)
    check(all(t.search(k) == [i for kk, i in ref if kk == k] for k in range(0, 701, 7)), "order %d: search" % order)
    lo, hi = 100, 350
    check_eq(t.range(lo, hi), [p for p in ref if lo <= p[0] <= hi], "order %d: range(100, 350)" % order)
check_eq(t.range(-5, -1), [], "an empty range")
t = BPlusTree(3)
for k in range(1, 8):
    t.insert(k, k)
check_eq((t.stats()["height"], t.root.keys), (2, [3, 5]), "1 to 7 in order 3: two levels, root [3, 5]")
for k in range(8, 11):
    t.insert(k, k)
check_eq((t.stats()["height"], t.root.keys), (3, [7]), "and 8 to 10: the root splits, 7 pushed up")

# 8.5
for order, fill in ((4, 0.9), (10, 0.5), (50, 1.0), (3, 0.9), (3, 0.5), (5, 0.7)):
    pairs = sorted((rng.randint(0, 5000), i) for i in range(4000))
    t = BPlusTree.bulk_load(pairs, order, fill)
    n = max(2, int(order * fill))
    keys = len(set(k for k, _ in pairs))
    s = t.stats()
    check(valid(t), "bulk load (order %d, fill %.1f): every rule" % (order, fill))
    check_eq((s["keys"], s["leaves"]), (keys, -(-keys // n)), "  %d keys in leaves of %d" % (keys, n))
    check_eq(t.range(1000, 1200), [p for p in pairs if 1000 <= p[0] <= 1200], "  and the same range")
check_eq(BPlusTree.bulk_load([(1, "x")], 4).search(1), ["x"], "one pair")
report("test_bptree")
