"""bench_graphs.py: the two graph tasks of Session 29 used and measured in Python, as bench_graphs.c with smaller
grids: the critical path of the training pipeline of data/pipeline.txt, and the widest path from a depot at the
centre of road grids whose roads carry loads of 5 to 40 tonnes."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from given import wgraph_of  # noqa: E402
from graphs import critical_path, widest  # noqa: E402

DATA = os.path.join(HERE, "..", "data")


def bench_plan():
    try:
        critical_path(wgraph_of(range(2), [(0, 1)]), {0: 2, 1: 3})
    except NotImplementedError:
        print("critical_path (step 29.7) is not written yet")
        return
    dur, deps, order = {}, [], {}
    with open(os.path.join(DATA, "pipeline.txt")) as f:
        for line in f:                          # task minutes dependency ...
            w = line.split()
            if w:
                dur[w[0]] = int(w[1])
                deps.extend((d, w[0]) for d in w[2:])       # the dependency must end first
                for name in [w[0]] + w[2:]:
                    order.setdefault(name)      # the tasks in the order of their first mention, as in C
    end, finish, prev = critical_path(wgraph_of(order, deps), dur)
    work = sum(dur.values())
    print("../data/pipeline.txt: %d tasks, %d dependencies, %d minutes of work in all" % (len(dur), len(deps), work))
    if end < 0:
        print("the plan has a cycle: it can never finish")
        return
    t = max(finish, key=finish.get)             # the first task that ends last
    chain = []
    while t is not None:
        chain.append(t)
        t = prev[t]
    print("with as many machines as needed it ends after %d minutes (%.1f hours), %.1f times\n"
          "faster than one machine; the critical path, %d tasks (ending at minute):"
          % (end, end / 60, work / end, len(chain)))
    line = ""
    for i, t in enumerate(reversed(chain)):
        item = "%s (%d)%s" % (t, finish[t], " ->" if i < len(chain) - 1 else "")
        if len(line) + len(item) + 1 > 82:
            print(line)
            line = ""
        line += (" " if line else "  ") + item
    print(line)


def road_grid(sd):
    """The road grid of bench_graphs.c, with the same random numbers: 5 to 40 tonnes a road."""
    r = Rng(296)
    edges = []
    for y in range(sd):
        for x in range(sd):
            u = y * sd + x
            if x + 1 < sd:
                edges.append((u, u + 1, 5 + r.below(36)))
            if y + 1 < sd:
                edges.append((u, u + sd, 5 + r.below(36)))
    return wgraph_of(range(sd * sd), edges, True)


def bench_widest():
    try:
        widest(wgraph_of(range(3), [(0, 1, 5), (1, 2, 7), (0, 2, 3)], True), 0)
    except NotImplementedError:
        print("widest (step 29.8) is not written yet")
        return
    print("\nwidest from a depot at the centre of side x side road grids of 5 to 40 tonnes a road;\n"
          "times: median of 3 runs; the share of the junctions that a lorry of each load can reach")
    print("%5s %9s %9s %9s %9s %9s" % ("side", "junctions", "ms", ">= 15 t", ">= 20 t", ">= 26 t"))
    for sd in (50, 100, 200, 400):
        g = road_grid(sd)
        s = sd // 2 * sd + sd // 2
        t = best_of(3, widest, g, s)
        width, _ = widest(g, s)
        n = sd * sd
        share = [100 * sum(1 for w in width.values() if w >= load) / n for load in (15, 20, 26)]
        print("%5d %9d %9.1f %8.1f%% %8.1f%% %8.1f%%" % (sd, n, 1e3 * t, *share))
        del g


bench_plan()
bench_widest()
