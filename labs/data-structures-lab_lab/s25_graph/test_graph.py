"""test_graph.py: tests of graph.py (Session 25). The random tests use the same seeds as test_graph.c, and must give
the same totals."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from graph import graph_of, transpose, bfs, path_to, dfs, topo_kahn, find_cycle  # noqa: E402


def rand_edges(r):
    """A random graph as in test_graph.c: n in 1 .. 60 and m in 0 .. 3n edges (u, v); the weights are drawn too, so
    that the numbers come in the same order as in C, but not used."""
    n = 1 + r.below(60)
    m = r.below(3 * n + 1)
    edges = []
    for _ in range(m):
        u = r.below(n)
        v = r.below(n)
        r.below(9)
        edges.append((u, v))
    return n, edges


# ---- 25.6
E = [(0, 1), (2, 0), (0, 3), (1, 2), (3, 2)]
check_eq(graph_of(range(4), E), {0: [1, 3], 1: [2], 2: [0], 3: [2]}, "the directed graph of 5 edges")
check_eq(graph_of(range(4), E, True), {0: [1, 2, 3], 1: [0, 2], 2: [0, 1, 3], 3: [0, 2]}, "the same, undirected")
check_eq(graph_of(range(3), []), {0: [], 1: [], 2: []}, "no edges")
check_eq(list(graph_of("cab", [("a", "b")])), ["c", "a", "b"], "the vertices in the order given")
check_eq(transpose(graph_of(range(4), E)), {0: [2], 1: [0], 2: [1, 3], 3: [0]}, "the transpose")

r = Rng(251)                                        # against the edges listed again, vertex by vertex
entries = h = bad = 0
for t in range(100):
    n, edges = rand_edges(r)
    und = t % 2 == 1
    g = graph_of(range(n), edges, und)
    for u in range(n):
        want = []
        for a, b in edges:
            if a == u:
                want.append(b)
            if und and b == u:
                want.append(a)
        bad += g[u] != want
        h += sum((i + 1) * (v + 1) for i, v in enumerate(g[u]))
    entries += sum(len(g[u]) for u in g)
check_eq(bad, 0, "random graphs")
print("  graph_of: 100 random graphs, %d entries of the lists, checksum %d" % (entries, h))

# ---- 25.7
grid = []                                           # a 3 x 4 grid of cells, numbered row by row, as in C
for u in range(12):
    if u % 4 < 3:
        grid.append((u, u + 1))
    if u < 8:
        grid.append((u, u + 4))
g = graph_of(range(12), grid, True)
check_eq(list(bfs(g, 0)[0]), [0, 1, 4, 2, 5, 8, 3, 6, 9, 7, 10, 11], "the order in which bfs reaches the cells")
dist, parent = bfs(g, 0)
check_eq(dist, {v: v // 4 + v % 4 for v in range(12)}, "the distances in a 3 x 4 grid")
check_eq(parent[0], None, "the parent of the start")
p = path_to(parent, 11)
check(len(p) == 6 and p[0] == 0 and p[-1] == 11 and all(b in g[a] for a, b in zip(p, p[1:])),
      "a shortest path from 0 to 11")
check_eq(path_to(parent, 0), [0], "the path from 0 to 0")
dist, parent = bfs(graph_of(range(4), [(0, 1), (1, 2), (3, 0)]), 0)
check_eq((3 in dist, path_to(parent, 3)), (False, []), "3 reaches 0, but 0 does not reach 3")
dist, parent = bfs(graph_of(["home", "lab", "lib", "cafe"], [("home", "lab"), ("lab", "lib"), ("home", "cafe")],
                            True), "lib")
check_eq(path_to(parent, "cafe"), ["lib", "lab", "home", "cafe"], "a graph of names")

r = Rng(252)                                        # against shortest distances found by relaxing every edge
reached = sumd = sump = bad = 0
for t in range(100):
    n, edges = rand_edges(r)
    s = r.below(n)
    g = graph_of(range(n), edges, t % 2 == 1)
    dist, parent = bfs(g, s)
    ref = {s: 0}
    for _ in range(n):
        for u in range(n):
            if u in ref:
                for v in g[u]:
                    if v not in ref or ref[u] + 1 < ref[v]:
                        ref[v] = ref[u] + 1
    bad += dist != ref or parent[s] is not None
    for v in dist:
        sumd += dist[v]
        sump += 0 if parent[v] is None else parent[v] + 1
        if v != s:                                  # the parent is one edge closer, and joined to v
            bad += dist[parent[v]] + 1 != dist[v] or v not in g[parent[v]]
    reached += len(dist)
check_eq(bad, 0, "random graphs")
print("  bfs: 100 random graphs, %d vertices reached; sum of dist %d, of parent+1 %d" % (reached, sumd, sump))


# ---- 25.8
def ref_dfs(g, u, order, parent):
    """The recursive version."""
    order.append(u)
    for v in g[u]:
        if v not in parent:
            parent[v] = u
            ref_dfs(g, v, order, parent)


order, parent = dfs(graph_of(range(5), [(0, 1), (0, 2), (1, 3), (2, 3), (3, 0)]), 0)
check_eq(order, [0, 1, 3, 2], "0, down to 1, to 3; back to 0, then 2 (3 is visited)")
check_eq(parent, {0: None, 1: 0, 3: 1, 2: 0}, "the parents")

r = Rng(253)                                        # against the recursive version
visited = h = bad = 0
for t in range(100):
    n, edges = rand_edges(r)
    s = r.below(n)
    g = graph_of(range(n), edges, t % 2 == 1)
    order, parent = dfs(g, s)
    rorder, rparent = [], {s: None}
    ref_dfs(g, s, rorder, rparent)
    bad += order != rorder or parent != rparent
    h += sum((i + 1) * (v + 1) for i, v in enumerate(order))
    visited += len(order)
check_eq(bad, 0, "random graphs")
print("  dfs: 100 random graphs, %d vertices visited, checksum of the orders %d" % (visited, h))

LONG = 200000                                       # a path of 200000 vertices: far too deep for Python's recursion
order, parent = dfs(graph_of(range(LONG), [(k, k + 1) for k in range(LONG - 1)], True), 0)
check(len(order) == LONG and order[-1] == LONG - 1 and parent[LONG - 1] == LONG - 2, "a path of 200000 vertices")


# ---- 25.9 and 25.10
def order_ok(g, order):
    """Every vertex of the order comes after all its predecessors, and every vertex left out has a predecessor that
    is also left out (so no more could be added)."""
    pos = {v: i for i, v in enumerate(order)}
    if len(pos) != len(order):
        return False                                # a repeat
    blocked = set()
    for u in g:
        for v in g[u]:
            if v in pos and (u not in pos or pos[u] >= pos[v]):
                return False
            if v not in pos and u not in pos:
                blocked.add(v)
    return all(v in pos or v in blocked for v in g)


def cycle_ok(g, done, cyc):
    """A cycle of g: one or more distinct vertices, none done, with the edges cyc[i] -> cyc[i + 1] and back to
    cyc[0]."""
    k = len(cyc)
    return k >= 1 and len(set(cyc)) == k and all(c not in done and cyc[(i + 1) % k] in g[c] for i, c in enumerate(cyc))


def topo_and_cycle(g):
    order = topo_kahn(g)
    done = set(order)
    cyc = find_cycle(transpose(g), done)
    if cyc and not cycle_ok(g, done, cyc):
        cyc = None                                  # not a cycle: counted as wrong below
    return order, cyc


check_eq(topo_and_cycle(graph_of(range(5), [(0, 1), (1, 2), (2, 0), (2, 3), (4, 3)])), ([4], [1, 2, 0]),
         "0 -> 1 -> 2 -> 0 and 4 -> 3: only 4 is ordered; the walk 0, 2, 1 turned round")
check_eq(topo_and_cycle(graph_of(range(2), [(0, 1), (1, 1)])), ([0], [1]), "a loop is a cycle of one vertex")
check_eq(topo_and_cycle(graph_of(range(5), [(3, 1), (3, 0), (1, 2), (0, 2), (2, 4)])), ([3, 1, 0, 2, 4], []),
         "no cycle")
cg = graph_of(["x", "W", "z", "y", "loss"], [("x", "z"), ("W", "z"), ("z", "loss"), ("y", "loss")])
check_eq(topo_kahn(cg), ["x", "W", "y", "z", "loss"], "a graph of names")

r = Rng(254)                                        # random graphs with no cycle: every edge goes up a random ranking
total = h = bad = 0
for t in range(100):
    n, edges = rand_edges(r)
    rank = list(range(n))
    for i in range(n - 1, 0, -1):                   # Fisher-Yates
        j = r.below(i + 1)
        rank[i], rank[j] = rank[j], rank[i]
    dag = [(u, v) if rank[u] < rank[v] else (v, u) for u, v in edges if u != v]
    g = graph_of(range(n), dag)
    order, cyc = topo_and_cycle(g)
    bad += len(order) != n or not order_ok(g, order) or cyc != []
    h += sum((i + 1) * (v + 1) for i, v in enumerate(order))
    total += len(order)
check_eq(bad, 0, "random graphs with no cycle")
print("  topo_kahn: 100 random graphs, no cycle, %d vertices ordered, checksum %d" % (total, h))

r = Rng(255)                                        # random graphs, most with a cycle
ordered = cycles = cyclen = h = 0
for t in range(100):
    n, edges = rand_edges(r)
    g = graph_of(range(n), edges)
    order, cyc = topo_and_cycle(g)
    bad += not order_ok(g, order) or cyc is None or (len(order) < n) != (len(cyc) > 0)
    h += sum((i + 1) * (v + 1) for i, v in enumerate(order))
    if cyc:
        h += sum(1000 * (i + 1) * (v + 1) for i, v in enumerate(cyc))
        cycles += 1
        cyclen += len(cyc)
    ordered += len(order)
check_eq(bad, 0, "random graphs")
print("  topo_kahn, find_cycle: 100 random graphs, %d vertices ordered, %d cycles found\n"
      "  (%d vertices in all), checksum %d" % (ordered, cycles, cyclen, h))

report("test_graph.py")
