"""deque.py: a deque in a circular buffer that grows, written as deque.c is, and the sliding-window maximum with
Python's own deque, collections.deque (Session 8)."""
from collections import deque


class Deque:
    """The fields of the deque of deque.h: a record, used by the functions below."""

    def __init__(self):
        self.buf = []              # a list of length cap, used as a circle: buf[head], buf[head+1], ...
        self.cap = self.head = self.n = 0
        self.grows = 0


def dq_get(d, i):
    if not 0 <= i < d.n:
        raise IndexError(i)
    return d.buf[(d.head + i) % d.cap]


def grow(d):
    # TODO 8.5: Make a list of twice the room (at least 4), copy the n elements from the front in order
    raise NotImplementedError("TODO 8.5")


def dq_push_back(d, x):
    # TODO 8.6: Grow if full; the new element goes n places after head, round the circle
    raise NotImplementedError("TODO 8.6")


def dq_push_front(d, x):
    if d.n == d.cap:
        grow(d)
    d.head = (d.head - 1) % d.cap          # Python's % of a negative number is never negative: -1 % 8 == 7
    d.buf[d.head] = x
    d.n += 1


def dq_pop_front(d):
    # TODO 8.7: Take the element at head and move head one step forward round the circle
    raise NotImplementedError("TODO 8.7")


def dq_pop_back(d):
    if d.n == 0:
        raise IndexError("pop from an empty deque")
    i = (d.head + d.n - 1) % d.cap
    x, d.buf[i] = d.buf[i], None
    d.n -= 1
    return x


def window_max(a, k, stats=None):
    """The largest element of each window a[i:i+k], in O(n) time, with collections.deque of indexes."""
    q, out, ops = deque(), [], 0
    # TODO 8.8: For each i: drop smaller elements from the back, append i, drop the front if it left the window
    if stats is not None:
        stats["ops"] = ops
    return out


def window_max_direct(a, k):
    return [max(a[i:i + k]) for i in range(len(a) - k + 1)]
