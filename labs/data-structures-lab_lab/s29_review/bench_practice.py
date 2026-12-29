"""bench_practice.py: the benchmark of the practice tasks in Python (Session 29), as bench_practice.c with smaller
sizes: merge_k against sorted, for 262 144 values in more and more runs; and two_colour on road grids, with one
diagonal road added near the start of the search or at its far end."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from given import wgraph_of  # noqa: E402
from practice import merge_k, two_colour  # noqa: E402

NV = 1 << 18


def bench_merge():
    try:
        merge_k([[1, 4], [2, 3]])
    except NotImplementedError:
        print("merge_k (step 29.5) is not written yet")
        return
    print("merge_k: %d values in k sorted runs of equal length, against sorted of all of them;\n"
          "times: median of 5 runs" % NV)
    print("%6s %10s %10s %10s %10s" % ("k", "merge ms", "ns/value", "sorted ms", "the same"))
    k = 2
    while k <= 2048:
        r = Rng(298)
        vals = [r.below(1000000000) for _ in range(NV)]
        n = NV // k
        runs = [sorted(vals[i * n:(i + 1) * n]) for i in range(k)]
        every = [x for run in runs for x in run]        # all the values, as they lie run after run
        tm = best_of(5, merge_k, runs)
        ts = best_of(5, sorted, every)
        same = "yes" if merge_k(runs) == sorted(every) else "NO"
        print("%6d %10.1f %10.1f %10.1f %10s" % (k, 1e3 * tm, 1e9 * tm / NV, 1e3 * ts, same))
        k *= 4


def grid(sd, diag):
    """The road grid of bench_practice.c: diag 1 adds the road 0 - (side + 1), diag 2 one at the far corner."""
    edges = []
    for y in range(sd):
        for x in range(sd):
            u = y * sd + x
            if x + 1 < sd:
                edges.append((u, u + 1))
            if y + 1 < sd:
                edges.append((u, u + sd))
    n = sd * sd
    if diag == 1:
        edges.append((0, sd + 1))
    elif diag == 2:
        edges.append((n - 1, n - 2 - sd))
    return wgraph_of(range(n), edges, True)


def bench_colour():
    try:
        two_colour(wgraph_of(range(3), [(0, 1), (1, 2)], True))
    except NotImplementedError:
        print("two_colour (step 29.6) is not written yet")
        return
    print("\ntwo_colour on side x side road grids; times: median of 3 runs; the grid alone can be\n"
          "coloured; one diagonal road makes a triangle, near the start or at the far corner")
    print("%6s %10s %10s %10s %12s %12s" % ("side", "junctions", "grid ms", "ns/junction", "near ms", "far ms"))
    for sd in (125, 250, 500):
        t, res = [], []
        for diag in range(3):
            g = grid(sd, diag)
            t.append(best_of(3, two_colour, g))
            res.append(two_colour(g))
            del g
        ok = res[0] is not None and res[1] is None and res[2] is None
        print("%6d %10d %10.1f %10.1f %12.3f %12.1f%s" % (sd, sd * sd, 1e3 * t[0], 1e9 * t[0] / (sd * sd),
                                                          1e3 * t[1], 1e3 * t[2], "" if ok else " WRONG"))


bench_merge()
bench_colour()
