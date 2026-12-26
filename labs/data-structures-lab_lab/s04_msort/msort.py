"""msort.py: merge sort in Python (Session 4). Unlike msort.c it returns a new list, as sorted() does; it counts
comparisons in stats["comparisons"] and the deepest level of recursion in stats["max_depth"]."""


def merge(left, right, stats):
    """A new sorted list of the elements of the sorted lists left and right."""
    # TODO 4.4: Walk along both lists with two indexes, then add what is left of either list
    return left + right


def msort(a, stats=None, depth=1):
    """A new sorted list of the elements of a."""
    if stats is None:
        stats = {"comparisons": 0, "max_depth": 0}
    # TODO 4.5: Record the depth, return short lists as they are, sort both halves, merge them
    return list(a)
