"""floyd.py: all shortest paths by the Floyd-Warshall algorithm in Python (Session 27, an extension), as floyd.c.
The vertices of a weighted graph g of Session 26 are numbered 0 .. n-1 in the order of g, and d and nxt are lists
of n rows of n entries."""
import math

INF = math.inf                                      # no path: INF + w is INF, and INF < x is False


def fw_init(g):
    """(d, nxt, names): d[i][j] is the weight of the lightest edge from the vertex numbered i to that numbered j (INF
    if there is none, and 0 on the diagonal unless a loop is lighter); nxt[i][j] is j where there is an edge, i on
    the diagonal and None elsewhere; names[i] is the vertex numbered i."""
    names = list(g)
    index = {v: i for i, v in enumerate(names)}
    n = len(names)
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    nxt = [[i if i == j else None for j in range(n)] for i in range(n)]
    for u in g:
        for v, w in g[u]:
            i, j = index[u], index[v]
            if w < d[i][j]:
                d[i][j], nxt[i][j] = w, j
    return d, nxt, names


def floyd(d, nxt):
    """The Floyd-Warshall algorithm, as floyd in floyd.c: changes d and nxt in place, and returns True if there is a
    negative cycle (some d[i][i] < 0)."""
    n = len(d)
    # TODO 27.7: For k outside, take row k of d once; for each i with d[i][k] not INF, take the way through k wherever it is shorter, with nxt[i][j] = nxt[i][k]
    raise NotImplementedError("TODO 27.7")


def fw_path(nxt, i, j):
    """A shortest path from i to j, as a list of vertex numbers read from nxt; [] if there is none."""
    # TODO 27.8: If nxt[i][j] is None there is no path; else start the list with i, and move i to nxt[i][j] until it is j
    raise NotImplementedError("TODO 27.8")
