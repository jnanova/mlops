"""quick.py: quicksort with Lomuto's partition, a random pivot and three-way partitioning (Session 17), as quick.c.
Ranges are half-open, a[lo:hi]. The record st (a Stats) counts the comparisons of two keys in st.compares and keeps
the deepest level of recursion in st.max_depth. Random pivots come from r, an Rng of ../common/rng.py, so that given
the same seed the C and the Python programs choose the same pivots."""

PIVOT_LAST, PIVOT_RANDOM = 0, 1


class Stats:
    def __init__(self):
        self.compares = 0
        self.max_depth = 0


def lomuto(a, lo, hi, st):
    """Partitions a[lo:hi] around x = a[hi-1]: a[lo:q] <= x, a[q] = x, a[q+1:hi] > x. Returns q."""
    x = a[hi - 1]
    i = lo
    # TODO 17.5: For j from lo to hi-2: if a[j] <= x (one comparison), swap it to a[i] and move i on; then put the pivot at i
    raise NotImplementedError("TODO 17.5")
    return i


def _qs_rec(a, lo, hi, pivot, st, r, depth):
    # TODO 17.6: Record the depth; stop below two keys; swap a random pivot to the end if asked; partition; sort both sides
    raise NotImplementedError("TODO 17.6")


def quick_sort(a, pivot, st, r=None):
    """Sorts the list a in place; r (an Rng) is needed for PIVOT_RANDOM."""
    _qs_rec(a, 0, len(a), pivot, st, r, 1)


def partition3(a, lo, hi, x, st):
    """Three-way partition of a[lo:hi] around the value x; returns (lt, gt) with a[lo:lt] < x, a[lt:gt] = x and
    a[gt:hi] > x."""
    lt, i, gt = lo, lo, hi
    # TODO 17.7: While i < gt: a smaller key swaps to a[lt]; a larger one swaps with a[gt-1]; an equal one stays
    raise NotImplementedError("TODO 17.7")
    return lt, gt


def _qs3_rec(a, lo, hi, st, r, depth):
    st.max_depth = max(st.max_depth, depth)
    # TODO 17.8: While two or more keys are left: a random x, partition3, the smaller part by recursion, the larger by the loop
    raise NotImplementedError("TODO 17.8")


def quick_sort3(a, st, r):
    """Sorts the list a in place with a random pivot and three-way partitioning."""
    _qs3_rec(a, 0, len(a), st, r, 1)
