"""test_floyd.py: tests of floyd.py (Session 27, an extension). The random tests use the same seeds as test_floyd.c,
and must give the same totals. The distances are checked against n rounds of relaxing every edge from each vertex
(the Bellman-Ford algorithm, written here as a reference)."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s26_paths"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from paths import wgraph_of  # noqa: E402
from floyd import INF, fw_init, floyd, fw_path  # noqa: E402

MAXN = 30


def rand_edges(r, lo, hi):
    n = 1 + r.below(MAXN)
    m = r.below(4 * n + 1)
    edges = []
    for _ in range(m):
        u = r.below(n)
        v = r.below(n)
        edges.append((u, v, lo + r.below(hi - lo + 1)))
    return n, edges


def relax_all(n, edges, s):
    """The reference: (dist, cycle), n rounds of relaxing every edge from s; cycle is True if round n + 1 could still
    lower a distance."""
    dist = [INF] * n
    dist[s] = 0
    for _ in range(n + 1):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            return dist, False
    return dist, True


# ---- the graph of Lecture 42, its vertices 1 .. 4 numbered 0 .. 3
g = wgraph_of(range(4), [(0, 1, 3), (0, 2, 8), (1, 2, 2), (2, 3, 1), (3, 2, 6), (3, 0, 2)])
d, nxt, names = fw_init(g)
check_eq(floyd(d, nxt), False, "no negative cycle")
check_eq(d, [[0, 3, 5, 6], [5, 0, 2, 3], [3, 6, 0, 1], [2, 5, 6, 0]], "the distances of Lecture 42")
check_eq(nxt, [[0, 1, 1, 1], [2, 1, 2, 2], [3, 3, 2, 3], [0, 0, 2, 3]], "the next vertices")
check_eq(fw_path(nxt, 1, 0), [1, 2, 3, 0], "the path from 2 to 1 in the numbers of the lecture")
check_eq(fw_path(nxt, 2, 2), [2], "the path from a vertex to itself")
g = wgraph_of(range(3), [(0, 1, 2), (1, 0, -3)])      # a negative cycle 0 -> 1 -> 0; and no path into 2
d, nxt, names = fw_init(g)
check_eq(floyd(d, nxt), True, "a negative cycle")
check(d[0][2] == INF and fw_path(nxt, 0, 2) == [], "no path into 2")
d, nxt, names = fw_init(wgraph_of("abc", [("a", "b", 4), ("b", "c", 1)]))
floyd(d, nxt)
check_eq([names[i] for i in fw_path(nxt, 0, 2)], ["a", "b", "c"], "names, through the list names")

# ---- random graphs
reached = sumd = hops = bad = 0
for seed in (273, 274):                             # 273: weights 0 .. 9; 274: -5 .. 9 with no cycle
    r = Rng(seed)
    for t in range(100):
        n, edges = rand_edges(r, 0 if seed == 273 else -5, 9)
        if seed == 274:                             # edges up a random ranking: no cycle at all
            rank = list(range(n))
            r.shuffle(rank)
            edges = [(u, v, w) if rank[u] < rank[v] else (v, u, w) for u, v, w in edges if u != v]
        g = wgraph_of(range(n), edges)
        d, nxt, _ = fw_init(g)
        bad += floyd(d, nxt)
        for s in range(n):
            dist, _ = relax_all(n, edges, s)
            for v in range(n):
                bad += d[s][v] != dist[v]
                if dist[v] == INF:
                    continue
                path = fw_path(nxt, s, v)       # a path of the right length
                length = sum(min(w for x, w in g[a] if x == b) for a, b in zip(path, path[1:]))
                bad += not path or len(path) > n or path[0] != s or path[-1] != v or length != dist[v]
                reached += 1
                sumd += dist[v]
                hops += len(path) - 1
check_eq(bad, 0, "random graphs")
print("  floyd: 200 random graphs, %d pairs joined, sum of dist %d,\n  %d edges on the paths" % (reached, sumd, hops))

r = Rng(275)                                        # weights -3 .. 9: a negative cycle, or not
found = 0
for t in range(100):
    n, edges = rand_edges(r, -3, 9)
    want = any(relax_all(n, edges, s)[1] for s in range(n))
    d, nxt, _ = fw_init(wgraph_of(range(n), edges))
    got = floyd(d, nxt)
    bad += got != want
    found += got
check_eq(bad, 0, "random graphs with negative weights")
print("  floyd: 100 random graphs with weights -3..9, %d with a negative cycle" % found)

report("test_floyd.py")
