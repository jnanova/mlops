"""graphs.py: two more graph tasks of Session 29 in Python, as graphs.c: the critical path of a plan of tasks by
Kahn's algorithm, and the widest path by a version of Dijkstra's algorithm. The graphs are made by wgraph_of of
given.py; the heap is heapq."""
import heapq
from collections import deque

WIDE_INF = (1 << 63) - 1                            # LLONG_MAX, as in graphs.h


# ---- 29C: the critical path of a plan of tasks --------------------------------------------------------------------
def critical_path(g, dur):
    """g is directed, with an edge u -> v when task u must end before task v can start; task v takes dur[v] >= 1.
    Kahn's algorithm takes the tasks in a topological order, with a queue that starts with the tasks of in-degree 0
    in the order of g. Returns (end, finish, prev): the time at which the last task ends (0 if there are none, -1 if
    g has a cycle), and two dictionaries: finish[v], the earliest time at which v can end, and prev[v], its
    predecessor that ends last (None if it has none; of two that end at the same time, the one taken first)."""
    indeg = {v: 0 for v in g}
    for u in g:
        for v, _ in g[u]:
            indeg[v] += 1
    finish = {v: dur[v] for v in g}                 # a task with no predecessor ends after its own time
    prev = {v: None for v in g}
    q = deque(v for v in g if indeg[v] == 0)
    taken, end = 0, 0
    # TODO 29.7: Kahn's loop: take u from q, count it and keep the largest finish in end; for each edge u -> v, raise finish[v] to finish[u] + dur[v] if that is larger (prev[v] = u), lower indeg[v], and append v when it reaches 0
    raise NotImplementedError("TODO 29.7")
    return (end if taken == len(g) else -1), finish, prev


# ---- 29D: the widest path -----------------------------------------------------------------------------------------
def widest(g, s):
    """g is undirected, and the weight of an edge is its capacity (at least 1). The width of a path is the smallest
    capacity on it. Returns (width, parent), two dictionaries with a key for each vertex reached: width[v], the
    largest width of a path from s to v (WIDE_INF for s), and parent[v], the vertex before v on such a path (None
    for s). As dijkstra of Session 26, but the heap gives out the widest pair first: it holds (-width, v)."""
    width, parent = {s: WIDE_INF}, {s: None}
    h = [(-WIDE_INF, s)]
    # TODO 29.8: Pop (p, u); pass it over if -p < width[u]; else for each pair (v, c) of g[u], if the smaller of width[u] and c beats width.get(v, 0), set width[v] and parent[v] and push (-width[v], v)
    raise NotImplementedError("TODO 29.8")
    return width, parent
