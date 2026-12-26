"""paths.py: shortest paths in Python (Session 26), as paths.c: Dijkstra's algorithm with the heap of Session 14
(heap.py), and the Bellman-Ford algorithm, with a negative cycle found when there is one. A weighted graph is a
dictionary that maps each vertex to the list of its pairs (neighbour, weight)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "s14_heap"))
from heap import Heap, heap_push, heap_pop  # noqa: E402   the heap of Session 14: items (pri, val)


def wgraph_of(vertices, edges, undirected=False):
    """The weighted graph with these vertices, in this order, and the edges (u, v, w): as graph_of of Session 25,
    with a pair (v, w) in the list of u for each edge, in the order of the edges."""
    g = {v: [] for v in vertices}
    for u, v, w in edges:
        g[u].append((v, w))
        if undirected:
            g[v].append((u, w))
    return g


def dijkstra(g, s):
    """Dijkstra's algorithm from s, as dijkstra in paths.c: returns (dist, parent, pops). dist and parent have a key
    for each vertex reached; parent[s] is None. Every weight must be >= 0."""
    dist, parent = {s: 0}, {s: None}
    h = Heap()
    heap_push(h, (0, s))
    pops = 0
    # TODO 26.4: Pop the nearest item; pass it over if it is stale; else relax each edge out of its vertex, pushing every neighbour whose distance falls
    raise NotImplementedError("TODO 26.4")
    return dist, parent, pops


def bellman_ford(g, s):
    """The Bellman-Ford algorithm from s, as bellman_ford in paths.c: returns (dist, parent, rounds, x). x is None
    if the last round changed nothing; otherwise round n lowered the distance of x, and a negative cycle can be
    reached from s."""
    dist, parent = {s: 0}, {s: None}
    # TODO 26.5: Rounds of relaxing every edge out of every vertex reached, until a round changes nothing or n rounds are made
    raise NotImplementedError("TODO 26.5")


def neg_cycle(parent, n, x):
    """The negative cycle that bellman_ford found, as neg_cycle in paths.c: a list [c0, c1, ..., ck-1] in the
    direction of the edges, c0 -> c1 -> ... -> ck-1 -> c0."""
    # TODO 26.6: Step back n times from x; from there, step back round the cycle collecting its vertices, then turn the list round
    raise NotImplementedError("TODO 26.6")
