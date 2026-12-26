"""test_fast.py: tests of fast.py (Session 28). kruskal_counting must keep exactly the edges that kruskal of Session
27 keeps, in the same order, and prim_heapq must give the same tree as prim. The random tests use the same seeds as
test_fast.c, and must give the same totals."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s26_paths"))
sys.path.insert(0, os.path.join(HERE, "..", "s27_mst"))
from labtest import check_eq, raises, report  # noqa: E402
from rng import Rng  # noqa: E402
from paths import wgraph_of  # noqa: E402
from mst import kruskal, prim  # noqa: E402
from fast import kruskal_counting, prim_heapq  # noqa: E402

MAXN = 30


def rand_edges(r, maxw):
    """A random graph as in test_fast.c: n in 1 .. 30 and m in 0 .. 4n edges (u, v, w), w in 0 .. maxw."""
    n = 1 + r.below(MAXN)
    m = r.below(4 * n + 1)
    edges = []
    for _ in range(m):
        u = r.below(n)
        v = r.below(n)
        edges.append((u, v, r.below(maxw + 1)))
    return n, edges


# ---- the graph of Lecture 43: a .. h = 0 .. 7
E = [(0, 1, 4), (0, 4, 7), (1, 2, 9), (1, 5, 8), (2, 3, 6), (2, 6, 2), (3, 7, 5), (4, 5, 10), (5, 6, 1), (6, 7, 12),
     (5, 2, 3), (3, 6, 11)]
check_eq(kruskal_counting(range(8), E, 12), ([8, 5, 0, 6, 4, 1, 3], 33), "kruskal_counting on the graph of Lecture 43")
raises(ValueError, kruskal_counting, range(8), E, 11)
check_eq(kruskal_counting(range(3), [], 5), ([], 0), "kruskal_counting: no edges")
check_eq(kruskal_counting(range(3), [(0, 1, 1), (1, 2, 1), (0, 2, 1)], 1), ([0, 1], 2), "equal weights, as kruskal")
g = wgraph_of(range(8), E, True)
check_eq(prim_heapq(g, 0), prim(g, 0), "prim_heapq on the graph of Lecture 43")

# ---- random graphs
bad, kept_all, total_all, h = 0, 0, 0, 0
for seed in (281, 282):                          # 281: weights 0 .. 20; 282: 0 .. 2, many equal weights
    r = Rng(seed)
    maxw = 20 if seed == 281 else 2
    for t in range(100):
        n, edges = rand_edges(r, maxw)
        kept, total = kruskal_counting(range(n), edges, maxw)
        bad += (kept, total) != kruskal(range(n), edges)
        h += sum((i + 1) * (k + 1) for i, k in enumerate(kept))
        kept_all += len(kept)
        total_all += total
        g = wgraph_of(range(n), edges, True)
        s = t % n                                # prim_heapq from one vertex: the tree of its piece, as prim
        bad += prim_heapq(g, s) != prim(g, s)
check_eq(bad, 0, "the same edges as kruskal, and the same trees as prim")
print("  kruskal_counting: 200 random graphs, %d edges kept, total weight %d,\n"
      "  checksum %d (the same edges as kruskal)" % (kept_all, total_all, h))
report("test_fast.py")
