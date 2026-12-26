"""inv.py: counting inversions by merge sort, and Kendall's tau (Session 20), as inv.c. An inversion of a list a is
a pair of indexes i < j with a[i] > a[j]; equal keys are not an inversion. As msort.py of Session 4, the merge sort
here returns new lists."""


def inv_brute(a):
    """The inversions of the list a by testing every pair: O(n^2)."""
    c = 0
    # TODO 20.5: Test every pair i < j and count those with a[i] > a[j]
    raise NotImplementedError("TODO 20.5")
    return c


def merge_count(left, right):
    """Merges the sorted lists left and right; returns (the merged list, the number of split inversions: pairs of a
    key of left and a smaller key of right)."""
    out = []
    i = j = c = 0
    # TODO 20.6: Merge as in Session 4; when the key of right is taken, it is smaller than the len(left) - i keys left in left: add them
    raise NotImplementedError("TODO 20.6")
    return out, c


def sort_count(a):
    """Returns (a sorted copy of the list a, the number of inversions of a), in O(n log n)."""
    # TODO 20.7: Below two keys: (a copy, 0). Else sort and count each half, merge them, and add the three counts
    raise NotImplementedError("TODO 20.7")


def kendall_tau(r1, r2):
    """Kendall's tau of two rankings of the same n >= 2 items (any hashable values): r1[p] is the item at place p
    of the first ranking, r2[p] of the second. tau = 1 - 4 d / (n (n-1)), where d is the number of pairs of items
    that the two rankings order differently."""
    n = len(r1)
    # TODO 20.8: pos2[item] = its place in r2; seq = the places in r2 of the items of r1, in order; d = its inversions
    raise NotImplementedError("TODO 20.8")
    return 1 - 4 * d / (n * (n - 1))
