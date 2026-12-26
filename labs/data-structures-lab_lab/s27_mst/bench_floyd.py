"""bench_floyd.py: all shortest paths used and measured in Python (Session 27, an extension), as bench_floyd.c with
smaller graphs: every quickest route of the town of data/town.txt by the Floyd-Warshall algorithm, checked against
Dijkstra's algorithm run from every junction, with the two junctions farthest apart and the junction from which
every other is quickest to reach; then Floyd-Warshall against Dijkstra from every vertex on sparse road grids and
on dense graphs."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s26_paths"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from paths import wgraph_of, dijkstra  # noqa: E402
from floyd import INF, fw_init, floyd, fw_path  # noqa: E402

DATA = os.path.join(HERE, "..", "data")
dijkstra({0: []}, 0)                            # a step not written yet stops the benchmark here
floyd(*fw_init({0: []})[:2])
fw_path(fw_init({0: []})[1], 0, 0)


def floyd_all(g):
    """Floyd-Warshall on g from the start: (d, nxt, names)."""
    d, nxt, names = fw_init(g)
    floyd(d, nxt)
    return d, nxt, names


def dijkstra_all(g):
    """Dijkstra from every vertex: a list of the dictionaries of distances, in the order of g."""
    return [dijkstra(g, s)[0] for s in g]


def same_distances(d, names, dd):
    """True if Floyd-Warshall's matrix d gives the distances of Dijkstra from every vertex (INF: not reached)."""
    return all(d[i][j] == dd[i].get(v, INF) for i in range(len(names)) for j, v in enumerate(names))


# ---- the town
with open(os.path.join(DATA, "town.txt")) as f:
    n, m = map(int, f.readline().split())
    roads = [tuple(map(int, line.split())) for line in f if line.strip()]
side = math.isqrt(n)
g = wgraph_of(range(n), roads, True)
tf, td = best_of(3, floyd_all, g), best_of(3, dijkstra_all, g)
d, nxt, names = floyd_all(g)
print("../data/town.txt: %d junctions (a %d x %d grid), %d two-way roads" % (n, side, side, len(roads)))
print("Floyd-Warshall: all %d x %d quickest times in %.1f ms;\n  Dijkstra from each junction: %.1f ms; %s times"
      % (n, n, 1e3 * tf, 1e3 * td, "the same" if same_distances(d, names, dijkstra_all(g)) else "DIFFERENT"))
a, b = max(((i, j) for i in range(n) for j in range(n)), key=lambda p: d[p[0]][p[1]])   # the first largest
far = [max(row) for row in d]                   # the eccentricity of each junction: its longest quickest time
c = far.index(min(far))
print("the two junctions farthest apart: %d (row %d, column %d) and %d (row %d, column %d),\n"
      "  %d minutes by the quickest route, over %d roads"
      % (a, a // side, a % side, b, b // side, b % side, d[a][b], len(fw_path(nxt, a, b)) - 1))
print("the centre: junction %d (row %d, column %d), from which every junction is within %d\n"
      "  minutes (%.1f on average); from junction 0, a corner, the farthest takes %d"
      % (c, c // side, c % side, far[c], sum(d[c]) / (n - 1), far[0]))


# ---- grids and dense graphs
def road_grid(side):
    """The road grid of bench_floyd.c, with the same random numbers: 1 to 9 minutes a road."""
    r = Rng(278)
    edges = []
    for y in range(side):
        for x in range(side):
            u = y * side + x
            if x + 1 < side:
                edges.append((u, u + 1, 1 + r.below(9)))
            if y + 1 < side:
                edges.append((u, u + side, 1 + r.below(9)))
    return wgraph_of(range(side * side), edges, True)


def dense(n):
    """n vertices with an edge i -> j of weight 1 to 999 for every pair i != j, as dense in bench_floyd.c."""
    r = Rng(279)
    return wgraph_of(range(n), [(i, j, 1 + r.below(999)) for i in range(n) for j in range(n) if i != j])


REPS = 3
print("\nFloyd-Warshall against Dijkstra from every vertex; times: median of %d runs;\n"
      "ratio: the time of Dijkstra from every vertex over that of Floyd-Warshall" % REPS)
print("%-7s %5s %7s %9s %11s %13s %7s" % ("graph", "size", "n", "m", "Floyd ms", "Dijkstra ms", "ratio"))
for what, size, g in [("grid", sd, road_grid(sd)) for sd in (10, 15, 20)] + [("dense", k, dense(k))
                                                                             for k in (50, 100, 200)]:
    tf, td = best_of(REPS, floyd_all, g), best_of(REPS, dijkstra_all, g)
    d, _, names = floyd_all(g)
    print("%-7s %5d %7d %9d %11.1f %13.1f %7.2f%s" % (what, size, len(g), sum(map(len, g.values())), 1e3 * tf,
                                                      1e3 * td, td / tf,
                                                      "" if same_distances(d, names, dijkstra_all(g))
                                                      else " DIFFERENT"))
print("(grid: a side x side road grid, with each road counted both ways in m;\n"
      " dense: n vertices, with an edge each way between every two)")
