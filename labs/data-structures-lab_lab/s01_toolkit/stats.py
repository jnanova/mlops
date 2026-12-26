"""stats.py: small statistics of a list of numbers (Session 1). The loops are written out, without the built-in
functions sum, max and sorted, so that they can be compared with the C version."""


def total(a):
    """a[0] + ... + a[n-1]; 0 for an empty list."""
    # TODO 1.5: Add up the elements with a for loop
    return 0


def max_of(a):
    """The largest element; raises ValueError for an empty list."""
    # TODO 1.6: Raise ValueError for an empty list, then keep the largest element seen so far
    return a[0]


def count_above(a, t):
    """How many elements are greater than t."""
    return sum(1 for x in a if x > t)


def median_of(a):
    """The lower median; a is not changed."""
    b = sorted(a)
    return b[(len(b) - 1) // 2]
