"""test_dsu.py: tests of dsu.py (Session 16). The random test uses the same seed as test_dsu.c and must count the
same steps."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from dsu import DSU, dsu_find, dsu_union, dsu_height, label_regions  # noqa: E402

d = DSU(10)
check_eq((d.sets, dsu_find(d, 7)), (10, 7), "ten singletons")
check_eq([dsu_union(d, 1, 2), dsu_union(d, 3, 4), dsu_union(d, 2, 4), dsu_union(d, 5, 6)], [True] * 4, "four unions")
check_eq([d.parent[x] for x in (2, 4, 3, 6)], [1, 3, 1, 5], "parents: 3 went under 1")
check_eq([d.rank[x] for x in (1, 3, 5, 2)], [2, 1, 1, 0], "ranks")
d.steps = 0
check_eq((dsu_find(d, 4), d.steps, d.parent[4]), (1, 2, 1), "find(4) follows two links and compresses the path")
check_eq((dsu_find(d, 4), d.steps), (1, 3), "then one link")
check_eq((dsu_union(d, 1, 4), d.sets), (False, 6), "already one set")
check(dsu_union(d, 6, 2) and d.parent[5] == 1 and d.rank[1] == 2, "rank 1 under rank 2, whatever the order")
check_eq(dsu_height(d), 2, "height")

# union(i+1, i) for i = 0 .. 998: with neither rule it builds a path; with union by rank, a star
for by_rank, compress in ((False, False), (True, False), (False, True)):
    d = DSU(1000, by_rank, compress)
    for i in range(999):
        dsu_union(d, i + 1, i)
    h1 = dsu_height(d)
    d.steps = 0
    f = dsu_find(d, 0)
    want = 1 if by_rank else 999
    check_eq((d.sets, h1, f, d.steps, dsu_height(d)), (1, want, want, want, 1 if (by_rank or compress) else 999),
             "a path of unions, by_rank=%s compress=%s" % (by_rank, compress))

# 3000 random unions and questions on 1000 elements (seed 35) against a list of set names
name, d, r, bad = list(range(1000)), DSU(1000), Rng(35), 0
for s in range(3000):
    x, y = r.below(1000), r.below(1000)
    if r.below(2):
        a, b = name[x], name[y]
        bad += dsu_union(d, x, y) != (a != b)
        name = [a if z == b else z for z in name]
    else:
        bad += (dsu_find(d, x) == dsu_find(d, y)) != (name[x] == name[y])
check_eq((bad, d.sets, d.steps), (0, 58, 4477), "random test (the same counts as test_dsu.c)")
check(dsu_height(d) <= 9, "union by rank: height at most log2(1000)")

d = DSU(20)
k, label = label_regions(d, ["##..#", "#..##", "..#..", "####."])
check_eq((k, label), (3, [0, 0, -1, -1, 1, 0, -1, -1, 1, 1, -1, -1, 2, -1, -1, 2, 2, 2, 2, -1]), "regions")
check_eq(d.sets, 12, "3 regions and 9 '.' pixels")
report("test_dsu.py")
