"""bench_paths.py: shortest paths used and measured in Python (Session 26), as bench_paths.c with smaller grids: the
quickest route across the town of data/town.txt by Dijkstra's algorithm, against the route of fewest roads by
breadth-first search; Dijkstra's algorithm against the Bellman-Ford algorithm on road grids, and heap.py against
heapq, the heap of the standard library; and a negative cycle, an arbitrage, in the exchange rates of
data/rates.txt, with the currencies' names as the vertices."""
import heapq
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s25_graph"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from graph import bfs, path_to  # noqa: E402
from paths import wgraph_of, dijkstra, bellman_ford, neg_cycle  # noqa: E402

DATA = os.path.join(HERE, "..", "data")
dijkstra({0: []}, 0)                            # a step not written yet stops the benchmark here
neg_cycle(bellman_ford({0: [(1, 2)], 1: [(0, -3)]}, 0)[1], 2, 0)

# ---- the town
with open(os.path.join(DATA, "town.txt")) as f:
    n, m = map(int, f.readline().split())
    roads = [tuple(map(int, line.split())) for line in f if line.strip()]
side = math.isqrt(n)
g = wgraph_of(range(n), roads, True)


def moves(path):
    """A route on the grid of junctions as moves: R right, L left, D down, U up."""
    step = {1: "R", -1: "L", side: "D", -side: "U"}
    return "".join(step[v - u] for u, v in zip(path, path[1:]))


t = n - 1
dist, parent, pops = dijkstra(g, 0)
path = path_to(parent, t)
print("../data/town.txt: %d junctions (a %d x %d grid), %d two-way roads, 1 to 9 minutes" % (n, side, side,
                                                                                               len(roads)))
print("Dijkstra from 0: %d items popped, %d junctions settled and %d stale items skipped" % (pops, len(dist),
                                                                                               pops - len(dist)))
print("a route is written as its moves: R right, L left, D down, U up")
print("the quickest route to junction %d: %d minutes over %d roads:\n  %s" % (t, dist[t], len(path) - 1,
                                                                               moves(path)))
plain = {u: [v for v, _ in g[u]] for u in g}    # the same graph without the weights, for bfs
hops, hpar = bfs(plain, 0)
hpath = path_to(hpar, t)
minutes = sum(min(w for x, w in g[u] if x == v) for u, v in zip(hpath, hpath[1:]))
print("the route of fewest roads (breadth-first search): %d roads, but %d minutes:\n  %s" % (len(hpath) - 1,
                                                                                               minutes, moves(hpath)))
bdist, bpar, rounds, x = bellman_ford(g, 0)
print("Bellman-Ford from 0: %s %d distances, in %d rounds (the last changed nothing)"
      % ("the same" if bdist == dist and x is None else "DIFFERENT", len(bdist), rounds))


# ---- road grids
def road_grid(side):
    """The road grid of bench_paths.c, with the same random numbers: junctions numbered row by row, a two-way road
    of 1 to 9 minutes between each two side by side."""
    r = Rng(264)
    edges = []
    for y in range(side):
        for x in range(side):
            u = y * side + x
            if x + 1 < side:
                edges.append((u, u + 1, 1 + r.below(9)))
            if y + 1 < side:
                edges.append((u, u + side, 1 + r.below(9)))
    return wgraph_of(range(side * side), edges, True), len(edges)


def dijkstra_heapq(g, s):
    """dijkstra of paths.py with heapq, the heap of the standard library (written in C), in place of heap.py."""
    dist, parent = {s: 0}, {s: None}
    h = [(0, s)]
    pops = 0
    while h:
        d, u = heapq.heappop(h)
        pops += 1
        if d > dist[u]:
            continue
        for v, w in g[u]:
            if v not in dist or d + w < dist[v]:
                dist[v], parent[v] = d + w, u
                heapq.heappush(h, (d + w, v))
    return dist, parent, pops


print("\nside x side road grids, 1 to 9 minutes a road; both algorithms start at the centre;\n"
      "times: median of 3 runs; ratio: the time of Bellman-Ford over that of Dijkstra")
print("%6s %9s %9s %12s %9s %9s %8s %7s" % ("side", "junctions", "roads", "Dijkstra ms", "pops", "B-F ms",
                                            "rounds", "ratio"))
for sd in (50, 100, 200):
    g, m = road_grid(sd)
    s = (sd // 2) * sd + sd // 2
    td = best_of(3, dijkstra, g, s)
    tb = best_of(3, bellman_ford, g, s)
    pops, rounds = dijkstra(g, s)[2], bellman_ford(g, s)[2]
    print("%6d %9d %9d %12.1f %9d %9.1f %8d %7.1f" % (sd, len(g), m, 1e3 * td, pops, 1e3 * tb, rounds, tb / td))
th = best_of(3, dijkstra_heapq, g, s)
same = dijkstra_heapq(g, s)[0] == dijkstra(g, s)[0]
print("Dijkstra on the %d x %d grid with heapq, the heap of the standard library (in C):\n"
      "  %.1f ms against %.1f ms with heap.py (%.1f times as fast), %s distances"
      % (sd, sd, 1e3 * th, 1e3 * td, td / th, "the same" if same else "DIFFERENT"))
del g

# ---- exchange rates
with open(os.path.join(DATA, "rates.txt")) as f:
    quotes = [(a, b, float(r)) for a, b, r in (line.split() for line in f if line.strip())]
names = list(dict.fromkeys(a for a, _, _ in quotes))     # the currencies, in order of first appearance
rate = {(a, b): r for a, b, r in quotes}


def weight(r):
    """-ln(r) in millionths, rounded to the nearest whole number: as weight in bench_paths.c."""
    return math.floor(-1e6 * math.log(r) + 0.5)


print("\n../data/rates.txt: %d currencies, %d rates, each weighted -ln(rate) in millionths" % (len(names),
                                                                                                 len(quotes)))
g = wgraph_of(names, [(a, b, weight(r)) for a, b, r in quotes])
dist, parent, rounds, x = bellman_ford(g, names[0])
cyc = neg_cycle(parent, len(g), x)
pairs = list(zip(cyc, cyc[1:] + cyc[:1]))
prod = math.prod(rate[p] for p in pairs)
print("Bellman-Ford from %s: round %d still lowered %s; the negative cycle found:" % (names[0], rounds, x))
print("  %s -> %s: weights %d in all, product of the rates %.6f" % (" -> ".join(cyc), cyc[0],
                                                                     sum(weight(rate[p]) for p in pairs), prod))
print("  1000 %s changed round it comes back as %.2f %s" % (cyc[0], 1000 * prod, cyc[0]))
rate["INR", "JPY"] /= 1.006                     # the quote put right: 0.6% less
g = wgraph_of(names, [(a, b, weight(rate[a, b])) for a, b, _ in quotes])
dist, parent, rounds, x = bellman_ford(g, names[0])
print("with the INR -> JPY quote put right (%.6g): %s; %d rounds" % (rate["INR", "JPY"], "no negative cycle"
                                                                      if x is None else "STILL A NEGATIVE CYCLE",
                                                                      rounds))
