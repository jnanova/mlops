"""given.py: the helpers given to the tasks of Session 29 in Python. The heap is heapq of the standard library, whose
pairs (pri, val) are ordered as the items of given.c; a graph is a dictionary of lists, as in Sessions 25 and 26."""


def wgraph_of(vertices, edges, undirected=False):
    """A graph as a dictionary: vertex -> list of pairs (neighbour, weight), in the order of edges, a list of triples
    (u, v, w), or of pairs (u, v) with weight 1. If undirected, each edge is listed both ways."""
    g = {v: [] for v in vertices}
    for e in edges:
        u, v, w = e if len(e) == 3 else (e[0], e[1], 1)
        g[u].append((v, w))
        if undirected:
            g[v].append((u, w))
    return g
