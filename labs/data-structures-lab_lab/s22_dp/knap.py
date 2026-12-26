"""knap.py: the 0/1 knapsack by a table, with the items traced back (Session 22), as knap.c. Items are 0..n-1, with
weights wt[i] >= 1 and values v[i] >= 0; the capacity is W."""


def knap_table(wt, v, W):
    """The table of Lecture 35 as a list of n + 1 rows: K[i][w] is the largest value of a set of the first i items
    (items 0..i-1) of weight at most w."""
    n = len(wt)
    K = [[0] * (W + 1)]                 # row 0: no items, no value
    # TODO 22.9: Row i: leave item i-1 out (the entry above), or, if it fits, take it with the best of row i-1 for the room left
    raise NotImplementedError("TODO 22.9")
    return K


def knap_items(K, wt, W):
    """The items of a best set, read back from the table, in decreasing order of index."""
    out = []
    # TODO 22.10: From row n and w = W upwards: if the entry differs from the one above, item i-1 was taken
    raise NotImplementedError("TODO 22.10")
    return out


def knap_value(wt, v, W):
    """The best value alone, in one row of W + 1 entries."""
    best = [0] * (W + 1)
    for i in range(len(wt)):
        for w in range(W, wt[i] - 1, -1):       # downwards: best[w - wt[i]] is still the old row
            if best[w - wt[i]] + v[i] > best[w]:
                best[w] = best[w - wt[i]] + v[i]
    return best[W]


def knap_brute(wt, v, W):
    """The best value by trying all 2^n sets of items, in Gray-code order, as a check."""
    n = len(wt)
    best = val = weight = 0
    inset = 0
    for s in range(1, 1 << n):
        i = (s & -s).bit_length() - 1   # the item that changes: the lowest set bit of s
        inset ^= 1 << i
        if inset >> i & 1:
            weight += wt[i]
            val += v[i]
        else:
            weight -= wt[i]
            val -= v[i]
        if weight <= W and val > best:
            best = val
    return best
