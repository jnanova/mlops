"""review.py: four practice tasks on Units 3 to 5, in Python (Session 24), as in review.c: checking that a tree is a
binary search tree, the running median with two heaps, merging overlapping intervals, and the longest increasing
subsequence. The four functions with a step are the practice; the rest is given."""
import heapq


# ---- 24A: is this tree a binary search tree? ----------------------------------------------------------------------
class TNode:
    __slots__ = ("key", "left", "right")

    def __init__(self, key, left=None, right=None):
        self.key, self.left, self.right = key, left, right


def bst_of(keys):
    """The keys inserted in this order into an empty binary search tree, repeats left out; None if keys is empty."""
    root = None
    for k in keys:
        if root is None:
            root = TNode(k)
            continue
        t = root
        while t.key != k:
            if k < t.key:
                if t.left is None:
                    t.left = TNode(k)
                t = t.left
            else:
                if t.right is None:
                    t.right = TNode(k)
                t = t.right
    return root


def is_bst(t, lo=None, hi=None):
    """True if every key of the tree t lies strictly between lo and hi (None: no bound) and t is a binary search
    tree: for every node, the keys of its left subtree are smaller than its key and those of its right subtree
    larger. An empty tree is one."""
    # TODO 24.5: Check t.key against the bounds, then each subtree with the bound that t.key adds
    raise NotImplementedError("TODO 24.5")


# ---- 24B: the running median with two heaps -----------------------------------------------------------------------
class RunMedian:
    """The fields of RunMedian in review.h. heapq has only min-heaps, so lo holds the NEGATIVES of the smaller half:
    its smallest entry, lo[0], is minus the largest value of that half. hi holds the larger half as it is."""

    def __init__(self):
        self.lo, self.hi, self.moves = [], [], 0


def rm_add(r, x):
    # TODO 24.6: Push x (negated) on lo if it is not above the top of lo, else on hi; move one top across if needed
    raise NotImplementedError("TODO 24.6")


def rm_median(r):
    """The lower median of the values added; IndexError if there are none."""
    if not r.lo:
        raise IndexError("median of no values")
    return -r.lo[0]


# ---- 24C: merging overlapping intervals ---------------------------------------------------------------------------
def merge_intervals(a):
    """The union of the half-open intervals (start, end) of a, as a new list of disjoint intervals in order with a
    gap between each two: intervals that overlap or touch are merged."""
    # TODO 24.7: Walk the intervals sorted by start; extend the last one of the result, or begin a new one
    raise NotImplementedError("TODO 24.7")


# ---- 24D: the longest increasing subsequence ----------------------------------------------------------------------
def lis(a):
    """A longest strictly increasing subsequence of a, as a list, with the table L and the ties of lis() in
    review.h."""
    # TODO 24.8: The same table, L and prev, and the same walk back from the best end
    raise NotImplementedError("TODO 24.8")
