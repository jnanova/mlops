"""bench_llist.py: memory per element of a Python list and of linked nodes, and the time to walk them (Session 6)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of, peak_memory  # noqa: E402
from llist import SList, sl_push, Node  # noqa: E402


class SlotNode:
    """A node with __slots__: no dictionary of attributes for each object."""
    __slots__ = ("val", "next")

    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def make_list(n):
    return [10**6 + i for i in range(n)]       # numbers above 256 are separate objects, as in most data


def make_nodes(cls, n):
    head = None
    for i in range(n):
        head = cls(10**6 + i, head)
    return head


def walk(head):
    s, p = 0, head
    while p is not None:
        s += p.val
        p = p.next
    return s


n = 100000
print("bytes per element (tracemalloc, n = %d):" % n)
# TODO 6.12: Measure the peak memory of a list of n numbers and of n nodes of each kind, divided by n
print("  (step 6.12)")
print()
print("%9s %12s %12s" % ("n", "sum(list)", "walk nodes"))
for n in (10000, 100000, 1000000):
    a = make_list(n)
    head = make_nodes(Node, n)
    ta = best_of(3, sum, a)
    tw = best_of(3, walk, head)
    print("%9d %9.1f ns %9.1f ns" % (n, 1e9 * ta / n, 1e9 * tw / n))
