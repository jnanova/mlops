"""bench_fast.py: what the profile bought, in Python (Session 28), as bench_fast.c with smaller grids: kruskal of
Session 27 (sorted with a key) against kruskal_counting (step 28.2), and prim (heap.py) against prim_heapq (step
28.3), on the road grids of bench_mst.py."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s26_paths"))
sys.path.insert(0, os.path.join(HERE, "..", "s27_mst"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from paths import wgraph_of  # noqa: E402
from mst import kruskal, prim  # noqa: E402
from fast import kruskal_counting, prim_heapq  # noqa: E402

kruskal([0, 1], [(0, 1, 1)])                    # a step not written yet stops the benchmark here
prim({0: []}, 0)
kruskal_counting([0, 1], [(0, 1, 1)], 1)
prim_heapq({0: []}, 0)


def road_grid(side):
    """The road grid of bench_mst.py and bench_fast.c, with the same random numbers."""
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


print("side x side road grids, roads of 1 to 99 metres; times: median of 3 runs;\n"
      "x: the time of the first over the time of the second")
HEAD = ("side", "roads", "kruskal ms", "counting ms", "x", "prim ms", "heapq ms", "x")
print("%5s %8s %10s %11s %5s %8s %8s %5s" % HEAD)
for sd in (125, 250, 500):
    edges = road_grid(sd)
    vertices = list(range(sd * sd))
    g = wgraph_of(vertices, edges, True)
    tk = best_of(3, kruskal, vertices, edges)
    tc = best_of(3, kruskal_counting, vertices, edges, 99)
    tp = best_of(3, prim, g, 0)
    th = best_of(3, prim_heapq, g, 0)
    same = kruskal(vertices, edges) == kruskal_counting(vertices, edges, 99) and prim(g, 0) == prim_heapq(g, 0)
    row = (sd, len(edges), 1e3 * tk, 1e3 * tc, tk / tc, 1e3 * tp, 1e3 * th, tp / th, "" if same else " DIFFERENT")
    print("%5d %8d %10.1f %11.1f %5.1f %8.1f %8.1f %5.1f%s" % row)
    del g, edges
print("(each row: the same roads kept, in the same order, by both Kruskals,\n"
      " and the same tree by both Prims)")
