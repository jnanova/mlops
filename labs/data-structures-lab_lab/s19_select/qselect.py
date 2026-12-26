"""qselect.py: quickselect and percentiles without sorting (Session 19), as qselect.c. The key of rank k of n keys
is the key that would be at index k if they were sorted (rank 0 is the smallest). The record cnt (a Counter) counts
the comparisons of two keys in cnt.compares. Random pivots come from r, an Rng of ../common/rng.py, so that given the
same seed the C and the Python programs choose the same pivots."""


class Counter:
    def __init__(self):
        self.compares = 0


def _partition(a, lo, hi, cnt, r):
    """Lomuto's partition of a[lo:hi] around a key chosen at random, as in Session 17: afterwards a[lo:q] <= a[q] and
    a[q+1:hi] > a[q]. Returns q."""
    k = lo + r.below(hi - lo)
    a[k], a[hi - 1] = a[hi - 1], a[k]
    x = a[hi - 1]
    i = lo
    for j in range(lo, hi - 1):
        cnt.compares += 1
        if a[j] <= x:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi - 1] = a[hi - 1], a[i]
    return i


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


def select_range(a, lo, hi, k, cnt, r):
    """The key of rank k (lo <= k < hi) within a[lo:hi], by quickselect. The keys of a[lo:hi] are rearranged:
    afterwards a[lo:k] <= a[k] <= a[k+1:hi]."""
    # TODO 19.4: While a[lo:hi] has two or more keys: partition it; return a[k] if the pivot landed at k; else keep the side that holds k
    raise NotImplementedError("TODO 19.4")
    return a[k]                          # one key is left, and it is at index k


def quickselect(a, k, cnt, r):
    return select_range(a, 0, len(a), k, cnt, r)


def select3_range(a, lo, hi, k, cnt, r):
    """The same with three-way partitioning around a random key: the keys equal to the pivot are done at once."""
    # TODO 19.5: While two or more keys are left: x = a random key of the range; _partition3 around x; return x if lt <= k < gt; else keep the part that holds k
    raise NotImplementedError("TODO 19.5")
    return a[k]


def quickselect3(a, k, cnt, r):
    return select3_range(a, 0, len(a), k, cnt, r)


def pct_rank(bp, n):
    """The rank of a percentile given in hundredths of a per cent (bp: 5000 is the 50th percentile, 9990 the
    99.9th), by the nearest-rank rule: ceil(bp n / 10000) - 1, and 0 for bp = 0. Integers only, as in qselect.c."""
    r = (bp * n + 9999) // 10000
    return 0 if r == 0 else r - 1


def percentiles(x, bps, cnt, r):
    """The percentiles bps[0] < bps[1] < ... of the list x (not empty), from a copy of x, which is left unchanged;
    by select3_range; each selection starts where the one before ended. Returns the list of the percentiles."""
    w = list(x)
    out = []
    lo = 0
    # TODO 19.6: For each percentile in turn: k = its rank; select it in w[lo:]; the next search can start at lo = k
    raise NotImplementedError("TODO 19.6")
    return out
