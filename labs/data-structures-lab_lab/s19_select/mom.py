"""mom.py: the median of medians, selection in worst-case linear time (Session 19, an extension), as mom.c. No random
numbers: the pivot is the median of the medians of groups of five. The record cnt (a Counter of qselect.py) counts
the comparisons of two keys in cnt.compares."""


def _isort(a, lo, hi, cnt):
    """Insertion sort of a[lo:hi] (Session 2): at most 10 comparisons for five keys."""
    for i in range(lo + 1, hi):
        v = a[i]
        j = i
        while j > lo:
            cnt.compares += 1
            if a[j - 1] <= v:
                break
            a[j] = a[j - 1]
            j -= 1
        a[j] = v


def _partition3(a, lo, hi, x, cnt):
    """Three-way partition of a[lo:hi] around the value x, as partition3 of Session 17; returns (lt, gt) with
    a[lo:lt] < x, a[lt:gt] = x and a[gt:hi] > x."""
    lt, i, gt = lo, lo, hi
    while i < gt:
        cnt.compares += 1
        if a[i] < x:
            a[lt], a[i] = a[i], a[lt]
            lt += 1
            i += 1
        else:
            cnt.compares += 1
            if a[i] > x:
                gt -= 1
                a[i], a[gt] = a[gt], a[i]
            else:
                i += 1
    return lt, gt


def medians_to_front(a, lo, hi, cnt):
    """Sorts each group of five keys of a[lo:hi] (the last group may be shorter) and moves the median of each group
    to the front: the medians end up in a[lo:lo+m]. Returns m, the number of groups."""
    m = 0
    # TODO 19.9: For each group of five keys from lo on (the last may be shorter): sort it with _isort, and swap its median to a[lo + m]
    raise NotImplementedError("TODO 19.9")
    return m


def mom_select(a, lo, hi, k, cnt):
    """The key of rank k (lo <= k < hi) within a[lo:hi], whose keys are rearranged, in O(n) comparisons for every
    input."""
    # TODO 19.10: Five keys or fewer: sort them. Else: medians to the front, x = their median by recursion, _partition3 around x, and go on in the part that holds k
    raise NotImplementedError("TODO 19.10")
