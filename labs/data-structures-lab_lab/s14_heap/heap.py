"""heap.py: a binary min-heap in a Python list, building a heap in linear time, heapsort and top-k (Session 14), as
heap.c. Items are pairs (pri, val), ordered by pri and then by val, which is how Python compares tuples. The record
cnt (a Counter, or a Heap) plays the part of the pointer long long *compares of the C functions."""


class Counter:
    def __init__(self):
        self.compares = 0


def item_less(x, y, cnt):
    cnt.compares += 1
    return x < y                            # tuples: by pri, then by val, as item_less in heap.c


def sift_up(a, i, cnt):
    # TODO 14.6: While a[i] is smaller than its parent a[(i-1)//2], swap them and go up
    raise NotImplementedError("TODO 14.6")


def sift_down(a, n, i, cnt):
    # TODO 14.7: Find the smaller child (one comparison); if it is smaller than a[i] (a second), swap and go down
    raise NotImplementedError("TODO 14.7")


def build_heap(a, cnt):
    # TODO 14.8: Sift down every node that has a child, from the last one, len(a)//2 - 1, back to the root
    raise NotImplementedError("TODO 14.8")


def heap_sort(a, cnt):
    """Sorts the list a into DEcreasing order, in place."""
    # TODO 14.9: Build a heap; then len(a)-1 times swap the smallest, a[0], to the end of the heap, shrink it and sift down
    raise NotImplementedError("TODO 14.9")


class Heap:
    """The fields of Heap in heap.h (the list a holds the n items)."""

    def __init__(self):
        self.a, self.compares = [], 0


def heap_push(h, x):
    h.a.append(x)
    sift_up(h.a, len(h.a) - 1, h)


def heap_pop(h):
    if not h.a:
        raise IndexError("pop from an empty heap")
    x, last = h.a[0], h.a.pop()
    if h.a:
        h.a[0] = last
        sift_down(h.a, len(h.a), 0, h)
    return x


def top_k(items, k, cnt):
    """The k largest of items, in decreasing order, with a min-heap of at most k items."""
    out = []
    # TODO 14.10: Fill the heap with the first k items; after that, an item larger than the root replaces it and sifts down. Finally sort the heap
    raise NotImplementedError("TODO 14.10")
    return out
