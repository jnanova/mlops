"""fast.py: Kruskal's and Prim's algorithms made faster where the profile points, in Python (Session 28): Kruskal's
algorithm with the counting sort of Session 18 (lsort.py), as fast.c, and Prim's algorithm with heapq, the heap of
the standard library, written in C, in place of heap.py."""
import heapq
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "s16_dsu"))
sys.path.insert(0, os.path.join(HERE, "..", "s18_lsort"))
from dsu import DSU, dsu_union  # noqa: E402       the disjoint sets of Session 16
from lsort import counting_sort  # noqa: E402      the counting sort of Session 18: records (key, val)


def kruskal_counting(vertices, edges, maxw):
    """kruskal of mst.py with trees = 1, for whole-number weights 0 .. maxw: returns (kept, total). The records
    (w, k) are put in order by counting_sort, which is stable, so the same edges are kept in the same order."""
    if any(not 0 <= w <= maxw for _, _, w in edges):
        raise ValueError("kruskal_counting: a weight is outside 0 .. %d" % maxw)
    index = {v: i for i, v in enumerate(vertices)}
    d = DSU(len(index))
    kept, total = [], 0
    # TODO 28.2: Sort the records (w, k) with counting_sort, then keep the edges in that order as in step 27.3
    raise NotImplementedError("TODO 28.2")
    return kept, total


def prim_heapq(g, s):
    """prim of mst.py with heapq: returns (parent, key, total), the same as prim, since heapq also gives out the
    smallest pair (w, v) first."""
    parent, key = {s: None}, {s: 0}
    done = set()
    h = [(0, s)]                                    # a plain list, kept a heap by heapq
    total = 0
    # TODO 28.3: The loop of step 27.4, with heapq.heappop(h) and heapq.heappush(h, item) in place of heap.py
    raise NotImplementedError("TODO 28.3")
    return parent, key, total
