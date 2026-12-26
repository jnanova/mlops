"""bench_graph.py: graphs used and measured in Python (Session 25), as bench_graph.c with smaller grids: the shortest
way through the maze of data/maze.txt by breadth-first search, and the way that depth-first search finds, with the
cells as pairs (row, column); both searches on large random grids, with their times and the memory of the
dictionary of lists; why the depth-first search keeps its own stack; and an order of evaluation of the computational
graph of data/compgraph.txt by Kahn's algorithm, then the cycle found when one wrong edge is added."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of, peak_memory  # noqa: E402
from rng import Rng  # noqa: E402
from graph import graph_of, transpose, bfs, path_to, dfs, topo_kahn, find_cycle  # noqa: E402

DATA = os.path.join(HERE, "..", "data")
graph_of([0], [])                               # a step not written yet stops the benchmark here
bfs({0: []}, 0)
dfs({0: []}, 0)
topo_kahn({0: []})
find_cycle({0: [0]}, set())

# ---- the maze
with open(os.path.join(DATA, "maze.txt")) as f:
    maze = [list(line.rstrip("\n")) for line in f]
H, W = len(maze), len(maze[0])
cells = [(y, x) for y in range(H) for x in range(W) if maze[y][x] != "#"]
edges = []
for y, x in cells:                              # each passage once: to the right, then down, as in C
    if x + 1 < W and maze[y][x + 1] != "#":
        edges.append(((y, x), (y, x + 1)))
    if y + 1 < H and maze[y + 1][x] != "#":
        edges.append(((y, x), (y + 1, x)))
g = graph_of(cells, edges, True)
s = next(c for c in cells if maze[c[0]][c[1]] == "S")
t = next(c for c in cells if maze[c[0]][c[1]] == "E")
dist, parent = bfs(g, s)
path = path_to(parent, t)
print("../data/maze.txt: %d rows of %d characters; %d open cells, %d passages" % (H, W, len(cells),
                                                                                           len(edges)))
print("breadth-first search from S reached %d cells; E is %d steps away (the dots):" % (len(dist),
                                                                                              dist[t]))
for y, x in path[1:-1]:
    maze[y][x] = "."
for row in maze:
    print("  " + "".join(row))
order, parent = dfs(g, s)
deepest = max(len(path_to(parent, c)) for c in cells)
print("depth-first search from S: the way to E in its tree takes %d steps, not %d;\n"
      "its stack was %d cells deep at the most" % (len(path_to(parent, t)) - 1, dist[t], deepest))


# ---- random grids
def grid_edges(side):
    """The grid of bench_graph.c, with the same random numbers: each cell open with probability 3/4, the top row all
    open; the cells are numbered row by row, 0 .. side*side - 1."""
    r = Rng(256)
    n = side * side
    is_open = [r.below(4) != 0 for _ in range(n)]
    is_open[:side] = [True] * side
    edges = []
    for u in range(n):
        if is_open[u]:
            if u % side + 1 < side and is_open[u + 1]:
                edges.append((u, u + 1))
            if u + side < n and is_open[u + side]:
                edges.append((u, u + side))
    return n, edges


print("\nside x side grids: each cell open with probability 3/4, the top row all open;\n"
      "both searches from the corner; times: median of 3 runs; MB: the dictionary of lists")
print("%6s %9s %9s %9s %8s %8s %7s %9s %9s" % ("side", "cells", "edges", "build ms", "BFS ms", "DFS ms", "MB",
                                              "reached", "farthest"))
for side in (250, 500, 1000):
    n, edges = grid_edges(side)
    tb = best_of(3, graph_of, range(n), edges, True)
    g, bytes_ = peak_memory(graph_of, range(n), edges, True)
    tq = best_of(3, bfs, g, 0)
    td = best_of(3, dfs, g, 0)
    dist, _ = bfs(g, 0)
    print("%6d %9d %9d %9.1f %8.1f %8.1f %7.1f %9d %9d" % (side, n, len(edges), 1e3 * tb, 1e3 * tq, 1e3 * td,
                                                         bytes_ / 1e6, len(dist), max(dist.values())))
    del g, dist, edges


# ---- why the explicit stack
def dfs_rec(g, u, seen):
    seen.add(u)
    for v in g[u]:
        if v not in seen:
            dfs_rec(g, v, seen)


line = graph_of(range(5000), [(k, k + 1) for k in range(4999)], True)
try:
    dfs_rec(line, 0, set())
    print("\nthe recursive search went 5000 calls deep")
except RecursionError:
    print("\na path of 5000 vertices: the recursive search fails with RecursionError, as Python\n"
          "allows %d calls at once; dfs, with its own stack, visits all %d" % (sys.getrecursionlimit(),
                                                                         len(dfs(line, 0)[0])))

# ---- the computational graph
with open(os.path.join(DATA, "compgraph.txt")) as f:
    rows = [line.split() for line in f if line.strip()]
names = {}                                      # a dictionary as an ordered set: the names in order of first appearance
edges = []
for node, op, *inputs in rows:
    names.setdefault(node)
    for x in inputs:                            # each input -> node
        names.setdefault(x)
        edges.append((x, node))
g = graph_of(names, edges)
print("\n../data/compgraph.txt: %d nodes and %d edges (input -> node); an order of evaluation\n"
      "by Kahn's algorithm:\n  %s" % (len(g), len(edges), " ".join(topo_kahn(g))))
g = graph_of(names, edges + [("loss", "h")])    # by a slip, h also takes loss as an input
order = topo_kahn(g)
cyc = find_cycle(transpose(g), set(order))
print("with one wrong edge, loss -> h, Kahn's algorithm orders only %d of the %d nodes;\n"
      "the cycle found: %s -> %s" % (len(order), len(g), " -> ".join(cyc), cyc[0]))
