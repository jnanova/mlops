"""test_heap.py: tests of heap.py (Session 14). The random tests use the same seeds as test_heap.c and must count the
same comparisons."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from heap import Counter, Heap, item_less, sift_up, sift_down, build_heap, heap_sort, heap_push, heap_pop, top_k  # noqa: E402,E501


def is_heap(a):
    """Every parent is not larger than its children."""
    return all(not a[i] < a[(i - 1) // 2] for i in range(1, len(a)))


def items(pri):
    """The items (pri, position): no two are equal."""
    return [(p, i) for i, p in enumerate(pri)]


def pris(a):
    return [p for p, _ in a]


a, c = items([2, 4, 3, 7, 5, 6, 1]), Counter()
sift_up(a, 6, c)
check_eq((pris(a), c.compares), ([1, 4, 2, 7, 5, 6, 3], 2), "sift_up: the new item 1 climbs to the root")
a, c = items([9, 2, 3, 4, 5, 6, 7]), Counter()
sift_down(a, 7, 0, c)
check_eq((pris(a), c.compares), ([2, 4, 3, 9, 5, 6, 7], 4), "sift_down: the root 9 sinks")
a, c = items([5, 3, 8, 1, 9, 2, 7]), Counter()
build_heap(a, c)
check_eq((pris(a), c.compares), ([1, 3, 2, 5, 9, 8, 7], 8), "build_heap")
c = Counter()
build_heap([], c)
build_heap([(4, 0)], c)
check_eq(c.compares, 0, "build_heap: no items, and one item")
a = items([5, 3, 8, 1, 9, 2, 7])
heap_sort(a, Counter())
check_eq(pris(a), [9, 8, 7, 5, 3, 2, 1], "heap_sort: decreasing order")

# the Heap record: 2000 random pushes and pops (seed 24); every pop must give the smallest item of a plain list
h, plain, bad, r = Heap(), [], 0, Rng(24)
try:
    heap_pop(h)
    check(False, "pop from an empty heap raises IndexError")
except IndexError:
    check(True, "pop from an empty heap raises IndexError")
for s in range(2000):
    if not plain or r.below(3) != 0:                    # push two times in three
        y = (r.below(1000), s)
        heap_push(h, y)
        plain.append(y)
    else:
        j = plain.index(min(plain))
        bad += heap_pop(h) != plain[j]
        plain[j] = plain[-1]
        plain.pop()
    if s % 250 == 249:
        bad += len(h.a) != len(plain) or not is_heap(h.a)
check_eq((bad, len(h.a), h.compares), (0, len(plain), 14768), "random pushes and pops (the same count as test_heap.c)")

# build_heap and heap_sort on 1000 random items (seed 25)
r = Rng(25)
a, c = [(r.below(500), i) for i in range(1000)], Counter()
build_heap(a, c)
check(is_heap(a) and c.compares < 2000, "build_heap: a heap, with fewer than 2 comparisons a key")
check_eq(c.compares, 1872, "build_heap: comparisons (the same as test_heap.c)")
heap_sort(a, c)
check(all(not a[i - 1] < a[i] for i in range(1, 1000)), "heap_sort: decreasing order")

# top_k: the 10 largest of 1000 random items (seed 26) are the first 10 after a sort
r = Rng(26)
a, c = [(r.below(100000), i) for i in range(1000)], Counter()
out = top_k(a, 10, c)
check_eq((len(out), c.compares), (10, 1266), "top_k: 10 items (the same count as test_heap.c)")
check_eq(out, sorted(a, reverse=True)[:10], "top_k: the 10 largest, largest first")
check_eq(top_k(a, 0, c), [], "top_k: k = 0")
out = top_k(a[:3], 5, c)
check(len(out) == 3 and out[0] >= out[1] >= out[2], "top_k: k larger than n")
report("test_heap.py")
