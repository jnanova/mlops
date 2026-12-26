"""test_practice.py: tests of practice.py (Session 29), as test_practice.c: merge_k against sorted, and two_colour
against trying every colouring of small graphs. The random tests use the same seeds as test_practice.c, and must
print the same totals."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from given import wgraph_of  # noqa: E402
from practice import merge_k, two_colour  # noqa: E402

# ---- merge_k
check_eq(merge_k([[1, 4, 9], [2, 3, 10, 11], [], [4, 5]]), [1, 2, 3, 4, 4, 5, 9, 10, 11], "merge_k of four runs")
check_eq(merge_k([]), [], "merge_k of no runs")
check_eq(merge_k([[]]), [], "merge_k of one empty run")
check_eq(merge_k([[2, 3, 10, 11]]), [2, 3, 10, 11], "merge_k of one run")
r = Rng(291)
bad, total, h = 0, 0, 0
for t in range(100):
    runs = []
    for i in range(r.below(13)):
        n = r.below(21)
        v = r.below(10)
        run = []
        for j in range(n):
            run.append(v)                       # a sorted run: each value 0 to 5 above the one before
            v += r.below(6)
        runs.append(run)
    got = merge_k(runs)
    bad += got != sorted(x for run in runs for x in run)
    for x in got:
        h = (h * 31 + x) % 1000000007
    total += len(got)
check_eq(bad, 0, "merge_k against sorted")
print("  merge_k: 100 random sets of runs, %d values, the same as sorting them all;\n  checksum %d" % (total, h))


# ---- two_colour
def colourable(n, edges):
    """Brute force: True if some colouring of the vertices 0 .. n-1 with 0 and 1 makes every edge join two colours."""
    return any(all((c >> u) & 1 != (c >> v) & 1 for u, v in edges) for c in range(1 << n))


def colours(n, edges):
    c = two_colour(wgraph_of(range(n), edges, True))
    return None if c is None else [c[v] for v in range(n)]


check_eq(colours(4, [(0, 1), (1, 2), (2, 3)]), [0, 1, 0, 1], "two_colour of a path")
check_eq(colours(4, [(0, 1), (1, 2), (2, 3), (3, 0)]), [0, 1, 0, 1], "two_colour of a square")
check_eq(colours(3, []), [0, 0, 0], "two_colour of three vertices and no edges")
check_eq(colours(4, [(0, 1), (2, 3)]), [0, 1, 0, 1], "two_colour of two pieces")
check_eq(colours(3, [(0, 1), (1, 2), (2, 0)]), None, "two_colour of a triangle")
check_eq(colours(4, [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]), None, "two_colour of a square with a diagonal")
check_eq(colours(2, [(0, 1), (1, 1)]), None, "two_colour with a loop")
r = Rng(292)
bad, yes = 0, 0
for t in range(200):
    n = 1 + r.below(12)
    m = r.below(2 * n + 1)
    edges = []
    for k in range(m):
        u = r.below(n)
        v = r.below(n)
        edges.append((u, v))
    c = colours(n, edges)
    bad += (c is not None) != colourable(n, edges)
    if c is not None:
        yes += 1
        bad += sum(c[u] == c[v] for u, v in edges)             # every edge joins two colours
        piece = list(range(n))                                  # piece[v]: the smallest vertex of v's piece
        changed = True
        while changed:
            changed = False
            for u, v in edges:
                a = min(piece[u], piece[v])
                if piece[u] != a or piece[v] != a:
                    changed, piece[u], piece[v] = True, a, a
        bad += sum(piece[v] == v and c[v] != 0 for v in range(n))   # each search starts with colour 0
check_eq(bad, 0, "two_colour against trying every colouring")
check(yes > 0, "some random graphs are two-colourable")
print("  two_colour: 200 random graphs, %d of them two-colourable, as trying every colouring finds" % yes)
report("test_practice.py")
