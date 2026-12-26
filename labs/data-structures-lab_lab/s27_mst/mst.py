"""mst.py: minimum spanning trees in Python (Session 27), as mst.c: Kruskal's algorithm with the disjoint sets of
Session 16 (dsu.py), and Prim's algorithm with the heap of Session 14 (heap.py), on the weighted graphs of Session 26:
dictionaries that map each vertex to its list of pairs (neighbour, weight)."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "s14_heap"))
sys.path.insert(0, os.path.join(HERE, "..", "s16_dsu"))
from heap import Heap, heap_push, heap_pop  # noqa: E402   the heap of Session 14: items (pri, val)
from dsu import DSU, dsu_union  # noqa: E402               the disjoint sets of Session 16, of 0 .. n-1


def kruskal(vertices, edges, trees=1):
    """Kruskal's algorithm, as kruskal in mst.c, on the vertices (a list) and the edges (u, v, w): returns (kept,
    total), the list of the numbers k of the edges kept, in the order in which they were kept, and their total
    weight. It stops when only `trees` trees are left."""
    index = {v: i for i, v in enumerate(vertices)}     # the disjoint sets are of the numbers 0 .. n-1
    d = DSU(len(index))
    order = sorted(range(len(edges)), key=lambda k: (edges[k][2], k))   # by weight, equal weights by number
    kept, total = [], 0
    # TODO 27.3: Take the edges in this order, and keep each edge whose ends are in two different sets, joining the sets, until only `trees` sets are left
    raise NotImplementedError("TODO 27.3")
    return kept, total


def prim(g, s):
    """Prim's algorithm from s, as prim in mst.c: returns (parent, key, total). parent and key have a key for each
    vertex of the tree: parent[v] is the vertex that joined v to the tree (None for s), and key[v] the weight of
    that edge (0 for s)."""
    parent, key = {s: None}, {s: 0}
    done = set()                                    # the vertices in the tree
    h = Heap()
    heap_push(h, (0, s))
    total = 0
    # TODO 27.4: Pop the lightest item; pass it over if its vertex is in the tree; else add the vertex, and push each neighbour outside the tree with a first or a lighter edge to it
    raise NotImplementedError("TODO 27.4")
    return parent, key, total
