"""test_graphs.py: tests of graphs.py (Session 29), as test_graphs.c: critical_path against raising every finish time
in rounds until nothing changes, and widest against a search that keeps only the edges of each capacity or more. The
random tests use the same seeds as test_graphs.c, and must print the same totals."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from labtest import check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from given import wgraph_of  # noqa: E402
from graphs import critical_path, widest, WIDE_INF  # noqa: E402


def plan(n, edges, dur):
    end, finish, prev = critical_path(wgraph_of(range(n), edges), dict(enumerate(dur)))
    return end, [finish[v] for v in range(n)], [-1 if prev[v] is None else prev[v] for v in range(n)]


# ---- critical_path
E = [(0, 2), (1, 2), (1, 3), (2, 4), (3, 4), (4, 5)]
check_eq(plan(6, E, [3, 2, 4, 1, 5, 2]), (14, [3, 2, 7, 3, 12, 14], [-1, -1, 0, 1, 2, 4]), "the plan of six tasks")
check_eq(plan(3, [(0, 2), (1, 2)], [2, 2, 1])[2][2], 0, "of two predecessors that end together, the first")
check_eq(plan(4, [(0, 1), (1, 2), (2, 0), (3, 0)], [3, 2, 4, 1])[0], -1, "a plan with a cycle")
check_eq(critical_path({}, {})[0], 0, "no tasks")


def by_rounds(n, edges, dur):
    """The reference: raise finish[v] for every edge, in rounds, until a round changes nothing; -1 for a cycle."""
    fin = list(dur)
    for _ in range(n + 1):
        changed = False
        for u, v in edges:
            if fin[u] + dur[v] > fin[v]:
                fin[v] = fin[u] + dur[v]
                changed = True
        if not changed:
            return max(fin, default=0), fin
    return -1, fin


bad, cycles, total = 0, 0, 0
for seed in (293, 294):                         # 293: edges from lower to higher rank (no cycle); 294: any
    r = Rng(seed)
    for t in range(100):
        n = 1 + r.below(20)
        m = r.below(3 * n + 1)
        dur = []
        for v in range(n):
            dur.append(1 + r.below(9))
        rank = list(range(n))
        r.shuffle(rank)                         # a random order of the tasks, by Fisher-Yates
        edges = []
        for k in range(m):
            a = r.below(n)
            b = r.below(n)
            if seed == 293 and rank[a] > rank[b]:
                a, b = b, a                     # from the lower rank to the higher
            if seed == 294 or a != b:           # with seed 293 a loop is left out; with 294 it is a cycle
                edges.append((a, b))
        end, finish, prev = plan(n, edges, dur)
        want, ref = by_rounds(n, edges, dur)
        bad += end != want
        if end == -1:
            cycles += 1
        else:
            total += end
            bad += finish != ref
            for v in range(n):                  # prev[v]: a predecessor that ends last, or none
                p = prev[v]
                if p < 0:
                    bad += any(b == v for _, b in edges)
                else:
                    bad += (p, v) not in edges or finish[p] + dur[v] != finish[v]
check_eq(bad, 0, "critical_path against raising the finish times in rounds")
print("  critical_path: 200 random plans, %d with a cycle; the others end at %d in all,\n"
      "  as raising the finish times in rounds finds" % (cycles, total))

# ---- widest
g = wgraph_of(range(6), [(0, 1, 4), (0, 2, 2), (1, 2, 5), (1, 3, 1), (2, 3, 3), (3, 4, 6)], True)
check_eq(widest(g, 0), ({0: WIDE_INF, 1: 4, 2: 4, 3: 3, 4: 3}, {0: None, 1: 0, 2: 1, 3: 2, 4: 3}), "widest from 0")
check_eq(widest(g, 5), ({5: WIDE_INF}, {5: None}), "widest from a vertex with no edges")
r = Rng(297)
bad, total = 0, 0
for t in range(100):
    n = 1 + r.below(15)
    m = r.below(3 * n + 1)
    edges = []
    for k in range(m):
        u = r.below(n)
        v = r.below(n)
        edges.append((u, v, 1 + r.below(9)))
    s = r.below(n)
    width, parent = widest(wgraph_of(range(n), edges, True), s)
    ref = {}
    for c in range(9, 0, -1):                   # the reference: a search on the edges of capacity >= c
        seen, stack = {s}, [s]
        while stack:
            u = stack.pop()
            ref.setdefault(u, c)                # the largest c that reaches u
            for a, b, w in edges:
                if w >= c and u in (a, b):
                    x = b if a == u else a
                    if x not in seen:
                        seen.add(x)
                        stack.append(x)
    ref[s] = WIDE_INF
    bad += width != ref
    for v, p in parent.items():                 # an edge p - v of capacity >= width[v], with p as wide
        if v != s:
            bad += not any({a, b} == {p, v} and w >= width[v] for a, b, w in edges) or width[p] < width[v]
    total += sum(w for v, w in width.items() if v != s)
check_eq(bad, 0, "widest against a search on the edges of each capacity or more")
print("  widest: 100 random graphs, widths %d in all (the source left out), as a search\n"
      "  on the edges of each capacity or more finds" % total)
report("test_graphs.py")
