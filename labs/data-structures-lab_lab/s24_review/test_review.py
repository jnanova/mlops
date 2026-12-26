"""test_review.py: tests of review.py (Session 24). The random tests use the same seeds as test_review.c, and must
give the same totals."""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, raises, report  # noqa: E402
from rng import Rng  # noqa: E402
from review import TNode, bst_of, is_bst, RunMedian, rm_add, rm_median, merge_intervals, lis  # noqa: E402


# ---- 24A
def inorder(t):
    """The nodes of t in order, without recursion."""
    out, stack = [], []
    while stack or t is not None:
        while t is not None:
            stack.append(t)
            t = t.left
        t = stack.pop()
        out.append(t)
        t = t.right
    return out


def increasing(nodes):
    return all(nodes[k - 1].key < nodes[k].key for k in range(1, len(nodes)))


check_eq(is_bst(None), True, "an empty tree")
check_eq(is_bst(TNode(7)), True, "one node")
check_eq(is_bst(TNode(10, TNode(5), TNode(20))), True, "10 with children 5 and 20")
check_eq(is_bst(TNode(10, TNode(20), TNode(5))), False, "10 with children 20 and 5")
check_eq(is_bst(TNode(10, TNode(5, None, TNode(12)), TNode(20))), False,
         "12 in the left subtree of 10, although it is the right child of 5")
check_eq(is_bst(TNode(10, TNode(5), TNode(20, TNode(8)))), False, "8 in the right subtree of 10")
check_eq(is_bst(TNode(10, None, TNode(10))), False, "a repeated key")
check_eq(is_bst(TNode(-2 ** 63, None, TNode(2 ** 63 - 1))), True, "the smallest and the largest long long")
path = bst_of(list(range(500)))                     # keys in increasing order: a path of 500 nodes
check_eq(is_bst(path), True, "a path of 500 nodes")
inorder(path)[-1].key = 250
check_eq(is_bst(path), False, "the deepest key of the path changed to 250")

# 300 random trees; in about half, one key changed at random (seed 241)
r, valid, nodes_total = Rng(241), 0, 0
for _ in range(300):
    n = 1 + r.below(60)
    t = bst_of([r.below(1000) for _ in range(n)])
    nodes = inorder(t)
    if r.below(2):
        i = r.below(len(nodes))
        nodes[i].key = r.below(1000)
    ok = is_bst(t)
    check_eq(ok, increasing(nodes), "random tree: is_bst against the in-order walk")
    valid += ok
    nodes_total += len(nodes)
check_eq((valid, nodes_total), (162, 9165), "random trees (the same totals as test_review.c)")


# ---- 24B
m = RunMedian()
raises(IndexError, rm_median, m)
got = []
for x in (5, 15, 1, 3, 8, 7, 9, 10, 20, 2):
    rm_add(m, x)
    got.append(rm_median(m))
check_eq(got, [5, 5, 5, 3, 5, 5, 7, 7, 8, 7], "medians of 5, 15, 1, 3, 8, 7, 9 (E3.9 of the theory course), 10, 20, 2")

# 5000 random values with repeats, each median checked against a sorted list (seed 242); then 1000 increasing ones
m, ref, r, total, bad = RunMedian(), [], Rng(242), 0, 0
for _ in range(5000):
    x = r.below(1000) - 500
    rm_add(m, x)
    k = len(ref)
    ref.append(x)
    while k > 0 and ref[k - 1] > x:              # insertion into the sorted list
        ref[k] = ref[k - 1]
        k -= 1
    ref[k] = x
    med = rm_median(m)
    bad += med != ref[(len(ref) - 1) // 2]
    bad += not (len(m.lo) == len(m.hi) or len(m.lo) == len(m.hi) + 1)
    bad += bool(m.hi) and -m.lo[0] > m.hi[0]
    total += med
check_eq((bad, total, m.moves), (0, 38591, 2520), "random stream (the same totals as test_review.c)")
m = RunMedian()
for x in range(1, 1001):
    rm_add(m, x)
check_eq((rm_median(m), len(m.lo), len(m.hi), m.moves), (500, 500, 500, 499), "1 to 1000 in increasing order")


# ---- 24C
check_eq(merge_intervals([]), [], "no intervals")
check_eq(merge_intervals([(1, 3), (2, 6), (8, 10), (15, 18)]), [(1, 6), (8, 10), (15, 18)], "two overlap")
check_eq(merge_intervals([(1, 4), (4, 5)]), [(1, 5)], "two touch")
check_eq(merge_intervals([(1, 10), (2, 3), (4, 5)]), [(1, 10)], "two inside a third")
check_eq(merge_intervals([(5, 7), (1, 2), (2, 3), (9, 12), (6, 9)]), [(1, 3), (5, 12)], "not in order")
check_eq(merge_intervals([(3, 4), (1, 2)]), [(1, 2), (3, 4)], "a gap of one")


def covered_runs(a, size=130):
    """The union of the intervals, from the unit cells [t, t + 1) that they cover."""
    cover = [False] * size
    for s, e in a:
        for t in range(s, e):
            cover[t] = True
    runs, t = [], 0
    while t < size:
        if cover[t]:
            s = t
            while t < size and cover[t]:
                t += 1
            runs.append((s, t))
        t += 1
    return runs


# 500 random sets of 1 to 30 intervals (seed 243)
r, pieces, length = Rng(243), 0, 0
for _ in range(500):
    a = []
    for _ in range(1 + r.below(30)):
        s = r.below(100)
        a.append((s, s + 1 + r.below(20)))
    got = merge_intervals(a)
    check_eq(got, covered_runs(a), "random intervals: merged against the cells they cover")
    pieces += len(got)
    length += sum(e - s for s, e in got)
check_eq((pieces, length), (1436, 38572), "random intervals (the same totals as test_review.c)")


# ---- 24D
def lis_brute(a):
    """The length of a longest strictly increasing subsequence, by trying every subsequence, longest first."""
    for k in range(len(a), 0, -1):
        for c in combinations(a, k):
            if all(c[i] < c[i + 1] for i in range(k - 1)):
                return k
    return 0


def is_subsequence(s, a):
    it = iter(a)
    return all(any(x == y for y in it) for x in s)


check_eq(lis([]), [], "no values")
check_eq(lis([7]), [7], "one value")
check_eq(lis([3, 10, 2, 1, 20]), [3, 10, 20], "3, 10, 2, 1, 20")
check_eq(lis([5, 4, 3, 2, 1]), [5], "decreasing: the first value")
check_eq(lis([2, 2, 2]), [2], "equal values: strictly increasing")
check_eq(lis([5, 2, 8, 6, 3, 6, 9, 7]), [2, 3, 6, 9], "5, 2, 8, 6, 3, 6, 9, 7 (Tutorial 12 of the theory course)")
check_eq(lis([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]), [0, 4, 6, 9, 13, 15],
         "0 to 15 in bit-reversed order: the ties of review.h")
check_eq(lis([1, 3, 2, 4]), [1, 3, 4], "the first predecessor among equals")

# 200 random arrays of 0 to 10 values below 10, against the search of every subsequence (seed 244)
r, total = Rng(244), 0
for _ in range(200):
    a = [r.below(10) for _ in range(r.below(11))]
    s = lis(a)
    good = len(s) == lis_brute(a) and all(s[i] < s[i + 1] for i in range(len(s) - 1)) and is_subsequence(s, a)
    check(good, "random array %s: lis() gave %s" % (a, s))
    total += len(s)
check_eq(total, 495, "random arrays (the same total as test_review.c)")
report("test_review.py")
