"""graph.py: graphs as dictionaries of lists, in Python (Session 25), with the searches of graph.c: breadth-first
search, depth-first search with an explicit stack, and Kahn's topological order, with a cycle found when there is
none. A vertex can be any value that can be a key of a dictionary: a number, a name, or a pair (row, column)."""
from collections import deque


def graph_of(vertices, edges, undirected=False):
    """The graph with these vertices, in this order, and the edges (u, v) of the list edges: a dictionary that maps
    each vertex to the list of its neighbours, in the order of the edges, as graph_build in graph.c. If undirected,
    each edge is also stored the other way, v -> u."""
    # TODO 25.6: An empty list for every vertex first; then append each edge to the list of its tail (and of its head)
    raise NotImplementedError("TODO 25.6")


def transpose(g):
    """The graph with every edge of g reversed, as graph_transpose in graph.c: the same vertices in the same order,
    and the predecessors of each vertex in the order of g."""
    gt = {v: [] for v in g}
    for u in g:
        for v in g[u]:
            gt[v].append(u)
    return gt


def bfs(g, s):
    """Breadth-first search from s: returns (dist, parent), two dictionaries with a key for each vertex reached, in
    the order in which they were reached. dist[v] is the number of edges of a shortest path from s to v, and
    parent[v] the vertex before v on it (None for s)."""
    # TODO 25.7: A deque as the queue: take vertices from its front, and put at its back each neighbour seen for the first time
    raise NotImplementedError("TODO 25.7")


def path_to(parent, t):
    """The vertices of the path from the start of the search to t, read back from parent; [] if t was not
    reached."""
    if t not in parent:
        return []
    path = []
    while t is not None:
        path.append(t)
        t = parent[t]
    return path[::-1]


def dfs(g, s):
    """Depth-first search from s with an explicit stack, in the order of the recursive version: returns (order,
    parent), the list of the vertices in the order of their first visit, and a dictionary with the vertex from which
    each was first visited (None for s)."""
    # TODO 25.8: Keep on the stack a pair (u, an iterator over the neighbours of u) for each vertex of the path; take the next neighbour of the top
    raise NotImplementedError("TODO 25.8")


def topo_kahn(g):
    """A topological order of the directed graph g by Kahn's algorithm, as topo_kahn in graph.c, with the vertices
    of in-degree 0 queued first in the order of g. It has fewer vertices than g if and only if g has a cycle."""
    # TODO 25.9: Count the in-degrees; the list of the order is also the queue: order[i:] is what is still to be taken
    raise NotImplementedError("TODO 25.9")


def find_cycle(gt, done):
    """A cycle of the directed graph g, as find_cycle in graph.c, from its transpose gt and the set done of the
    vertices that topo_kahn put in its order: a list [c0, c1, ..., ck-1] such that g has the edges c0 -> c1 -> ...
    -> ck-1 -> c0; [] if every vertex is done."""
    v = next((u for u in gt if u not in done), None)    # the first vertex not done
    if v is None:
        return []
    # TODO 25.10: Walk backwards, each time to the first predecessor not done, until a vertex comes again; the last part of the walk, turned round, is the cycle
    raise NotImplementedError("TODO 25.10")
