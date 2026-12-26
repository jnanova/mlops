"""bench_mst.py: minimum spanning trees used and measured in Python (Session 27), as bench_mst.c with smaller grids:
the cheapest network of roads that joins every junction of the town of data/town.txt, by Kruskal's and by Prim's
algorithm, set beside Dijkstra's tree of quickest routes; both algorithms timed on road grids, with the share of
Kruskal's time spent sorting; and the points of data/points.txt put into clusters by stopping Kruskal's algorithm at
five trees."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s25_graph"))
sys.path.insert(0, os.path.join(HERE, "..", "s26_paths"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from graph import path_to  # noqa: E402
from paths import wgraph_of, dijkstra  # noqa: E402
from mst import kruskal, prim, DSU, dsu_union  # noqa: E402
from dsu import dsu_find  # noqa: E402

DATA = os.path.join(HERE, "..", "data")
kruskal([0, 1], [(0, 1, 1)])                    # a step not written yet stops the benchmark here
prim({0: []}, 0)

# ---- the town
with open(os.path.join(DATA, "town.txt")) as f:
    n, m = map(int, f.readline().split())
    roads = [tuple(map(int, line.split())) for line in f if line.strip()]
print("../data/town.txt: %d junctions, %d two-way roads, %d minutes of road in all"
      % (n, len(roads), sum(w for _, _, w in roads)))
kept, kt = kruskal(list(range(n)), roads)
print("Kruskal: %d roads kept, %d minutes in all: the least that joins every junction" % (len(kept), kt))
g = wgraph_of(range(n), roads, True)
parent, key, pt = prim(g, 0)
shared = sum(parent[v] == u or parent[u] == v for u, v, _ in (roads[k] for k in kept))
print("Prim from 0: %d junctions, %d minutes; %d of the %d roads are in both trees"
      % (len(parent), pt, shared, len(kept)))
dist, dpar, _ = dijkstra(g, 0)
dt = sum(dist[v] - dist[u] for v, u in dpar.items() if u is not None)    # the minutes of each road of the tree
print("Dijkstra's tree of quickest routes from 0: %d roads, %d minutes in all" % (len(dpar) - 1, dt))
t = n - 1
path = path_to(parent, t)
print("from 0 to %d: %d minutes by the quickest route, %d along the tree (%d roads)"
      % (t, dist[t], sum(key[v] for v in path), len(path) - 1))
del g


# ---- road grids
def road_grid(side):
    """The road grid of bench_mst.c, with the same random numbers: junctions numbered row by row, a two-way road of
    1 to 99 metres between each two side by side."""
    r = Rng(277)
    edges = []
    for y in range(side):
        for x in range(side):
            u = y * side + x
            if x + 1 < side:
                edges.append((u, u + 1, 1 + r.below(99)))
            if y + 1 < side:
                edges.append((u, u + side, 1 + r.below(99)))
    return edges


def sort_only(edges):
    """The sort that kruskal does first, alone."""
    return sorted(range(len(edges)), key=lambda k: (edges[k][2], k))


print("\nside x side road grids, roads of 1 to 99 metres; times: median of 3 runs; sort: the\n"
      "part of Kruskal's time spent sorting the roads")
print("%6s %9s %9s %11s %8s %8s %12s" % ("side", "junctions", "roads", "Kruskal ms", "sort", "Prim ms", "metres"))
for sd in (125, 250, 500):
    edges = road_grid(sd)
    vertices = list(range(sd * sd))
    g = wgraph_of(vertices, edges, True)
    tk = best_of(3, kruskal, vertices, edges)
    ts = best_of(3, sort_only, edges)
    tp = best_of(3, prim, g, 0)
    kt, pt = kruskal(vertices, edges)[1], prim(g, 0)[2]
    print("%6d %9d %9d %11.1f %7.0f%% %8.1f %12d%s" % (sd, len(vertices), len(edges), 1e3 * tk, 100 * ts / tk,
                                                       1e3 * tp, kt, "" if kt == pt else " DIFFERENT"))
    del g, edges

# ---- clusters
CLUSTERS = 5
with open(os.path.join(DATA, "points.txt")) as f:
    pts = [tuple(map(int, line.split())) for line in f if line.strip()]
pairs = [(i, j, (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2)     # weighted by squared distance
         for i in range(len(pts)) for j in range(i + 1, len(pts))]
full, _ = kruskal(list(range(len(pts))), pairs)
tree, _ = kruskal(list(range(len(pts))), pairs, CLUSTERS)
print("\n../data/points.txt: %d points, %d pairs, each weighted by its squared distance" % (len(pts), len(pairs)))
print("Kruskal stopped at %d trees keeps %d edges; the longest kept is %.1f long"
      % (CLUSTERS, len(tree), math.sqrt(pairs[full[len(tree) - 1]][2])))
left = ", ".join("%.1f" % math.sqrt(pairs[k][2]) for k in full[len(tree):])
print("the %d edges of the full tree left out: %s" % (len(full) - len(tree), left))
d = DSU(len(pts))
for k in tree:
    dsu_union(d, pairs[k][0], pairs[k][1])
groups = {}                                     # root -> its points, in the order of their first point
for i, p in enumerate(pts):
    groups.setdefault(dsu_find(d, i), []).append(p)
print("the %d clusters (points, centre):" % len(groups), end="")
for j, ps in enumerate(groups.values()):
    print("%s%d at (%d, %d)" % ("\n  " if j % 3 == 0 else "; ", len(ps), sum(x for x, _ in ps) // len(ps),
                                sum(y for _, y in ps) // len(ps)), end="")
print()
