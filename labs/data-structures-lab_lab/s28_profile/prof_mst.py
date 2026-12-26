"""prof_mst.py: a program to profile in Python (Session 28), as prof_mst.c on a smaller grid: Kruskal's and Prim's
algorithms, once each, on a road grid of 200 x 200 junctions with roads of 1 to 99 metres, made as in bench_mst.py,
run under cProfile, the profiler of the standard library.

    python3 prof_mst.py         kruskal and prim of Session 27 (sorted with a key, and heap.py)
    python3 prof_mst.py fast    kruskal_counting and prim_heapq (counting sort, and heapq)

It prints the time of the two calls without the profiler and under it, and the ten functions that took the most
time themselves (tottime), with the number of calls and the time with all that they call (cumtime)."""
import cProfile
import os
import pstats
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s26_paths"))
sys.path.insert(0, os.path.join(HERE, "..", "s27_mst"))
from bench import best_of  # noqa: E402       (importing bench also stops at a step not written yet, in one line)
from rng import Rng  # noqa: E402
from paths import wgraph_of  # noqa: E402
from mst import kruskal, prim  # noqa: E402
from fast import kruskal_counting, prim_heapq  # noqa: E402

SIDE = 200
FAST = len(sys.argv) > 1 and sys.argv[1] == "fast"
if FAST:                                        # a step not written yet stops the program here
    kruskal_counting([0, 1], [(0, 1, 1)], 1), prim_heapq({0: []}, 0)
else:
    kruskal([0, 1], [(0, 1, 1)]), prim({0: []}, 0)
r = Rng(277)
edges = []
for y in range(SIDE):
    for x in range(SIDE):
        u = y * SIDE + x
        if x + 1 < SIDE:
            edges.append((u, u + 1, 1 + r.below(99)))
        if y + 1 < SIDE:
            edges.append((u, u + SIDE, 1 + r.below(99)))
vertices = list(range(SIDE * SIDE))
g = wgraph_of(vertices, edges, True)


def run():
    if FAST:
        return kruskal_counting(vertices, edges, 99), prim_heapq(g, 0)
    return kruskal(vertices, edges), prim(g, 0)


def name(func):
    """A short name for an entry (file, line, function) of the profile."""
    path, _, fn = func
    if path == "~":                                 # a function written in C: a built-in or a method
        fn = fn.strip("<>{}")
        fn = fn.replace("built-in method ", "").replace("builtins.", "").replace("_heapq.", "heapq.")
        return fn.replace("method '", "").replace("' of '", " of ").replace("' objects", "") + " (built-in)"
    return "%s (%s)" % (fn, os.path.basename(path))


t = best_of(3, run)                                 # the time without the profiler
prof = cProfile.Profile()
prof.enable()
(kept, kt), (parent, key, pt) = run()
prof.disable()
print("%d x %d grid, %d roads; Kruskal (%s): %d roads, %d metres;\nPrim (%s): %d junctions, %d metres"
      % (SIDE, SIDE, len(edges), "counting sort" if FAST else "sorted", len(kept), kt, "heapq" if FAST else "heap.py",
         len(parent), pt))
st = pstats.Stats(prof).stats                       # (file, line, function) -> (calls, ncalls, tottime, cumtime, ...)
total = sum(v[2] for v in st.values())
print("without the profiler: %.0f ms (median of 3 runs); under cProfile: %.0f ms in all;\n"
      "the ten functions that took the most time themselves:" % (1e3 * t, 1e3 * total))
print("  %6s %10s %9s %9s  %s" % ("share", "calls", "own ms", "with ms", "function"))
for func, (cc, nc, tt, ct, _) in sorted(st.items(), key=lambda kv: -kv[1][2])[:10]:
    print("  %5.1f%% %10d %9.1f %9.1f  %s" % (100 * tt / total, nc, 1e3 * tt, 1e3 * ct, name(func)))
