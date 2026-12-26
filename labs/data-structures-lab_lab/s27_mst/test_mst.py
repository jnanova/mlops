"""test_mst.py: tests of mst.py (Session 27). The random tests use the same seeds as test_mst.c, and must give the
same totals. A spanning forest is checked to be minimum by the cycle property: no edge outside it is lighter than the
heaviest edge of the path that the forest has between its ends."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s26_paths"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from paths import wgraph_of  # noqa: E402
from mst import kruskal, prim  # noqa: E402

MAXN = 30


def rand_edges(r, lo, hi):
    """A random graph as in test_mst.c: n in 1 .. 30 and m in 0 .. 4n edges (u, v, w), w in lo .. hi."""
    n = 1 + r.below(MAXN)
    m = r.below(4 * n + 1)
    edges = []
    for _ in range(m):
        u = r.below(n)
        v = r.below(n)
        edges.append((u, v, lo + r.below(hi - lo + 1)))
    return n, edges


def path_max(edges, tree, u, v):
    """The heaviest edge on the path from u to v in the forest of the edges numbered in tree; None if v is not
    reached from u."""
    best, stack = {u: None}, [u]
    while stack:
        x = stack.pop()
        if x == v:
            return best[x]
        for k in tree:
            a, b, w = edges[k]
            y = b if a == x else a if b == x else None
            if y is not None and y not in best:
                best[y] = w if best[x] is None else max(best[x], w)
                stack.append(y)
    return "unreached"


def pieces(n, edges):
    """The number of connected pieces of the graph."""
    root = list(range(n))

    def find(a):
        while root[a] != a:
            a = root[a]
        return a
    c = n
    for u, v, _ in edges:
        a, b = find(u), find(v)
        if a != b:
            root[a] = b
            c -= 1
    return c


# ---- the graph of Lecture 43: a .. h = 0 .. 7
E = [(0, 1, 4), (0, 4, 7), (1, 2, 9), (1, 5, 8), (2, 3, 6), (2, 6, 2), (3, 7, 5), (4, 5, 10), (5, 6, 1), (6, 7, 12),
     (5, 2, 3), (3, 6, 11)]
check_eq(kruskal(range(8), E), ([8, 5, 0, 6, 4, 1, 3], 33), "kruskal on the graph of Lecture 43")
check_eq(kruskal(range(8), E, 3), ([8, 5, 0, 6, 4], 18), "kruskal down to three trees")
parent, key, total = prim(wgraph_of(range(8), E, True), 0)
check_eq(total, 33, "prim: the total weight")
check_eq([parent[v] for v in range(8)], [None, 0, 6, 2, 0, 1, 5, 3], "prim: the parents")
check_eq([key[v] for v in range(8)], [0, 4, 2, 6, 7, 8, 1, 5], "prim: the keys")
P = [(0, 1, 5), (1, 2, -2), (2, 0, 3), (3, 4, 7), (2, 2, 1)]     # two pieces and a loop; a negative weight
check_eq(kruskal(range(5), P), ([1, 2, 3], 8), "kruskal: a forest of two trees")
g = wgraph_of(range(5), P, True)
parent, key, total = prim(g, 1)
check(total == 1 and set(parent) == {0, 1, 2}, "prim: the piece of 1")
parent, key, total = prim(g, 4)
check(total == 7 and parent == {4: None, 3: 4}, "prim: the piece of 4")
check_eq(kruskal("xyz", [("x", "y", 2), ("y", "z", 1), ("x", "z", 3)]), ([1, 0], 3), "names as vertices")

# ---- random graphs
r = Rng(271)                                        # weights -5 .. 20: Kruskal against the cycle property and Prim
kept_all = total_all = ptotal_all = h = bad = 0
for t in range(100):
    n, edges = rand_edges(r, -5, 20)
    kept, total = kruskal(range(n), edges)
    bad += len(kept) != n - pieces(n, edges)
    h += sum((i + 1) * (k + 1) for i, k in enumerate(kept))
    inside = set(kept)
    for k, (u, v, w) in enumerate(edges):           # the cycle property, for every edge left out
        if k not in inside:
            heavy = path_max(edges, kept, u, v)
            bad += heavy == "unreached" or (heavy is not None and heavy > w)
    g = wgraph_of(range(n), edges, True)
    ptotal, joined = 0, set()
    for s in range(n):                              # Prim from each piece: a minimum spanning forest
        if s not in joined:
            parent, key, part = prim(g, s)
            ptotal += part
            joined |= set(parent)
    bad += len(joined) != n or ptotal != total
    kept_all += len(kept)
    total_all += total
    ptotal_all += ptotal
check_eq(bad, 0, "random graphs")
print("  kruskal, prim: 100 random graphs, %d edges kept, total weight %d (Prim %d),\n"
      "  checksum %d" % (kept_all, total_all, ptotal_all, h))

r = Rng(272)                                        # stopping at k trees: a prefix of the full run
kept_k = total_all = 0
for t in range(100):
    n, edges = rand_edges(r, 1, 20)
    k = 1 + r.below(n)
    full, ftotal = kruskal(range(n), edges)
    kept, total = kruskal(range(n), edges, k)
    want = n - max(k, pieces(n, edges))
    bad += len(kept) != want or kept != full[:len(kept)] or total != sum(edges[i][2] for i in kept)
    kept_k += len(kept)
    total_all += total
check_eq(bad, 0, "random graphs, down to k trees")
print("  kruskal down to k trees: 100 random graphs, %d edges kept, total weight %d" % (kept_k, total_all))

report("test_mst.py")
