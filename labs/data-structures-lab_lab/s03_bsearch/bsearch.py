"""bsearch.py: binary search in a sorted list (Session 3), the same loops as bsearch.c."""

probes = 0          # the number of times the loops of the searches have run


def lower_bound(a, x):
    """The first i with a[i] >= x; len(a) if there is none."""
    global probes
    # TODO 3.4: The half-open loop of lower_bound in Python
    return len(a)


def upper_bound(a, x):
    """The first i with a[i] > x; len(a) if there is none."""
    global probes
    # TODO 3.5: upper_bound, count_equal and contains in Python
    return len(a)


def count_equal(a, x):
    return 0


def contains(a, x):
    return False
