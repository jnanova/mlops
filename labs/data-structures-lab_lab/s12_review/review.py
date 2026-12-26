"""review.py: four practice tasks on Units 1 and 2, in Python (Session 12), as in review.c: a stack with its
minimum, two numbers with a given sum, removing the k-th node from the end of a list, and a queue made of two
stacks. The four functions with a step are the practice; the rest is given."""


# ---- 12A: a stack that also gives its minimum ---------------------------------------------------------------------
class MinStack:
    """The fields of MinStack in review.h: val holds the values; min[i] is the smallest of val[0] .. val[i]."""

    def __init__(self):
        self.val, self.min = [], []


def ms_push(s, x):
    # TODO 12.5: Append x, and to min the smaller of x and the minimum below it
    raise NotImplementedError("TODO 12.5")


def ms_pop(s):
    if not s.val:
        raise IndexError("pop from an empty stack")
    s.min.pop()
    return s.val.pop()


def ms_min(s):
    if not s.min:
        raise IndexError("minimum of an empty stack")
    return s.min[-1]


# ---- 12B: two numbers with a given sum ----------------------------------------------------------------------------
def two_sum(a, target):
    """(i, j) with i < j and a[i] + a[j] == target: the pair with the smallest j, and for that j the smallest i.
    None if there is no such pair."""
    # TODO 12.6: Walk j along a; look for target - a[j] among the values seen so far (a dict of their first indexes)
    raise NotImplementedError("TODO 12.6")


# ---- 12C: removing the k-th node from the end of a list -----------------------------------------------------------
class LNode:
    __slots__ = ("val", "next")

    def __init__(self, val, next=None):
        self.val, self.next = val, next


def list_from(a):
    head = None
    for x in reversed(a):
        head = LNode(x, head)
    return head


def list_to(h):
    out = []
    while h is not None:
        out.append(h.val)
        h = h.next
    return out


def remove_kth_from_end(head, k):
    """Removes the k-th node from the end (k = 1 is the last node) in one pass over the list, and returns the new
    head. Raises IndexError, and leaves the list as it was, if k < 1 or the list has fewer than k nodes."""
    # TODO 12.7: From a dummy node before the head, send a lead k nodes ahead; move it and a trail together; unlink
    raise NotImplementedError("TODO 12.7")


# ---- 12D: a queue made of two stacks ------------------------------------------------------------------------------
class TSQueue:
    """The fields of TSQueue in review.h: joins are pushed on back and leaves popped from front; moves counts the
    values moved from back to front, and max_moves the most moved by one leave."""

    def __init__(self):
        self.back, self.front = [], []
        self.moves = self.max_moves = 0


def tq_join(q, x):
    q.back.append(x)


def tq_leave(q):
    """The value that joined first; raises IndexError if the queue is empty."""
    # TODO 12.8: If front is empty, move every value of back onto it (counting the moves); then pop front
    raise NotImplementedError("TODO 12.8")


def tq_size(q):
    return len(q.back) + len(q.front)
