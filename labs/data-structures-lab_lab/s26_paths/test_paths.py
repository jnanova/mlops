"""test_paths.py: tests of paths.py (Session 26). The random tests use the same seeds as test_paths.c, and must give
the same totals. The distances are checked against the Floyd-Warshall algorithm, written here as a reference."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from paths import wgraph_of, dijkstra, bellman_ford, neg_cycle  # noqa: E402

MAXN = 30


def rand_edges(r, lo, hi):
    """A random graph as in test_paths.c: n in 1 .. 30 and m in 0 .. 4n edges (u, v, w), w in lo .. hi."""
    n = 1 + r.below(MAXN)
    m = r.below(4 * n + 1)
    edges = []
    for _ in range(m):
        u = r.below(n)
        v = r.below(n)
        edges.append((u, v, lo + r.below(hi - lo + 1)))
    return n, edges


def floyd(g):
    """The reference: all shortest distances by Floyd-Warshall; None where there is no path."""
    n = len(g)
    d = [[0 if i == j else None for j in range(n)] for i in range(n)]
    for u in g:
        for v, w in g[u]:
            if d[u][v] is None or w < d[u][v]:
                d[u][v] = w
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] is not None and d[k][j] is not None and (d[i][j] is None or d[i][k] + d[k][j] < d[i][j]):
                    d[i][j] = d[i][k] + d[k][j]
    return d


def parents_ok(g, s, dist, parent):
    """Every vertex reached but s has a parent joined to it by an edge that gives its distance."""
    if set(parent) != set(dist) or parent[s] is not None:
        return False
    return all(any(x == v and dist[u] + w == dist[v] for x, w in g[u])
               for v, u in parent.items() if v != s)


# ---- fixed examples
g = wgraph_of(range(5), [(0, 1, 10), (0, 3, 5), (1, 2, 1), (1, 3, 2), (3, 1, 3), (3, 2, 9), (3, 4, 2), (2, 4, 4),
                         (4, 2, 6), (4, 0, 7)])            # Dijkstra's example of Lecture 40: s, t, x, y, z = 0 .. 4
dist, parent, pops = dijkstra(g, 0)
check_eq(pops, 8, "pops (5 settled; stale: (t, 10), (x, 13), (x, 14))")
check_eq([dist[v] for v in range(5)], [0, 8, 9, 5, 7], "the distances")
check_eq([parent[v] for v in range(5)], [None, 3, 1, 0, 3], "the parents")
g = wgraph_of(range(5), [(0, 1, 6), (0, 3, 7), (1, 2, 5), (1, 3, 8), (1, 4, -4), (2, 1, -2), (3, 2, -3), (3, 4, 9),
                         (4, 2, 7), (4, 0, 2)])            # the Bellman-Ford example of Lecture 41
dist, parent, rounds, x = bellman_ford(g, 0)
check(rounds <= 5 and x is None, "rounds and x")
check_eq([dist[v] for v in range(5)], [0, 2, 4, 7, -2], "the distances with negative weights")
check(parents_ok(g, 0, dist, parent), "the parents")
g = wgraph_of(range(4), [(0, 1, 1), (1, 2, -2), (2, 1, 1), (2, 3, 1)])    # a negative cycle 1 -> 2 -> 1
dist, parent, rounds, x = bellman_ford(g, 0)
check_eq(rounds, 4, "rounds with a negative cycle")
check(x is not None, "a vertex lowered in round n")
cyc = neg_cycle(parent, 4, x) if x is not None else []
check(sorted(cyc) == [1, 2], "the negative cycle 1 -> 2 -> 1")
g = wgraph_of(range(2), [(1, 0, 3)])                       # 1 is not reached from 0
dist, parent, pops = dijkstra(g, 0)
check(pops == 1 and dist == {0: 0} and parent == {0: None}, "dijkstra: one vertex reached")
dist, parent, rounds, x = bellman_ford(g, 0)
check(rounds == 1 and x is None and dist == {0: 0}, "bellman_ford: one vertex reached")
check_eq(list(wgraph_of("ab", [("a", "b", 2)], True).items()), [("a", [("b", 2)]), ("b", [("a", 2)])], "names")

# ---- random graphs
r = Rng(261)                                        # weights 0 .. 9: both algorithms against Floyd-Warshall
reached = sumd = pops = rounds = bad = 0
for t in range(100):
    n, edges = rand_edges(r, 0, 9)
    s = r.below(n)
    g = wgraph_of(range(n), edges, t % 2 == 1)
    ref = floyd(g)
    dd, dp, p = dijkstra(g, s)
    bd, bp, k, x = bellman_ford(g, s)
    pops += p
    rounds += k
    bad += x is not None or not parents_ok(g, s, dd, dp) or not parents_ok(g, s, bd, bp)
    bad += sum(dd.get(v) != ref[s][v] or bd.get(v) != ref[s][v] for v in range(n))
    reached += len(dd)
    sumd += sum(dd.values())
check_eq(bad, 0, "random graphs, weights 0..9")
print("  weights 0..9: %d vertices reached, sum of dist %d; %d pops, %d rounds" % (reached, sumd, pops, rounds))

r = Rng(262)                                        # weights -5 .. 9 with no cycle (edges go up a ranking)
reached = sumd = rounds = 0
for t in range(100):
    n, edges = rand_edges(r, -5, 9)
    rank = list(range(n))
    r.shuffle(rank)
    dag = [(u, v, w) if rank[u] < rank[v] else (v, u, w) for u, v, w in edges if u != v]
    s = r.below(n)
    g = wgraph_of(range(n), dag)
    ref = floyd(g)
    bd, bp, k, x = bellman_ford(g, s)
    rounds += k
    bad += x is not None or not parents_ok(g, s, bd, bp)
    bad += sum(bd.get(v) != ref[s][v] for v in range(n))
    reached += len(bd)
    sumd += sum(bd.values())
check_eq(bad, 0, "random graphs with no cycle")
print("  weights -5..9, no cycle: %d vertices reached, sum of dist %d, %d rounds" % (reached, sumd, rounds))

r = Rng(263)                                        # weights -3 .. 9: many graphs have a negative cycle
found = cyclen = h = rounds = 0
for t in range(100):
    n, edges = rand_edges(r, -3, 9)
    g = wgraph_of(range(n), edges)
    ref = floyd(g)
    want = any(ref[0][v] is not None and ref[v][v] < 0 for v in range(n))
    bd, bp, k, x = bellman_ford(g, 0)
    rounds += k
    bad += (x is not None) != want
    if x is not None:
        cyc = neg_cycle(bp, n, x)
        light = [min((w for y, w in g[u] if y == v), default=None) for u, v in zip(cyc, cyc[1:] + cyc[:1])]
        bad += None in light or len(set(cyc)) != len(cyc) or sum(w for w in light if w is not None) >= 0
        h += sum((i + 1) * (v + 1) for i, v in enumerate(cyc))
        found += 1
        cyclen += len(cyc)
    else:
        bad += sum(bd.get(v) != ref[0][v] for v in range(n))
check_eq(bad, 0, "random graphs with negative weights")
print("  weights -3..9: %d negative cycles found, %d vertices in all, checksum %d;\n"
      "  %d rounds" % (found, cyclen, h, rounds))

report("test_paths.py")
