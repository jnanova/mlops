"""bench_sched.py: interval scheduling measured in Python (Session 21), as bench_sched.c with smaller sizes: the
meetings of data/meetings.txt by earliest finish and by three other greedy rules, how often each rule falls short
on small random sets of requests, and the time of schedule on n random requests."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from sched import schedule, schedule_brute  # noqa: E402


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


RULES = {"earliest start": lambda q, left: q[0],
         "shortest": lambda q, left: q[1] - q[0],
         "fewest conflicts": lambda q, left: sum(overlaps(q, x) for x in left if x is not q)}


def by_rule(reqs, key):
    """Another greedy rule: take the request left with the smallest key (ties: the smaller id), drop it and every
    request that overlaps it, and repeat. Returns how many requests it takes."""
    left, taken = list(reqs), 0
    while left:
        g = min(left, key=lambda q: (key(q, left), q[2]))
        taken += 1
        left = [q for q in left if not overlaps(q, g)]
    return taken


def clock_time(minutes):
    return "%2d:%02d" % (8 + minutes // 60, minutes % 60)


schedule([(0, 10, 0), (2, 4, 1), (5, 7, 2)])            # a step not written yet stops the benchmark here
m = []
with open(os.path.join(HERE, "..", "data", "meetings.txt")) as f:
    for line in f:
        name, s, e = line.split()
        m.append((int(s), int(e), int(name[1:])))
out = schedule(m)
print("../data/meetings.txt: %d requests for one room; earliest finish takes %d:" % (len(m), len(out)))
for i, rid in enumerate(out):
    q = m[rid]                                          # the ids are 0 .. n-1, so m[id] is the request
    print("  m%02d %s-%s" % (rid, clock_time(q[0]), clock_time(q[1])), end="\n" if i % 4 == 3 or i == len(out) - 1
          else "")
print("the other rules take: " + ", ".join("%s %d" % (name, by_rule(m, key)) for name, key in RULES.items()))

print("\n1000 random sets of 1 to 12 requests (seed 83): how often each rule takes fewer than\n"
      "the search of every subset, and by how many at most")
r = Rng(83)
short_by, worst, ef_short = dict.fromkeys(RULES, 0), dict.fromkeys(RULES, 0), 0
for t in range(1000):
    n = 1 + r.below(12)
    reqs = []
    for i in range(n):
        st = r.below(30)
        reqs.append((st, st + 1 + r.below(10), i))
    best = schedule_brute(reqs)
    ef_short += len(schedule(reqs)) != best
    for name, key in RULES.items():
        d = best - by_rule(reqs, key)
        short_by[name] += d > 0
        worst[name] = max(worst[name], d)
print("  %-17s %4d times" % ("earliest finish", ef_short))
for name in RULES:
    print("  %-17s %4d times, by at most %d" % (name, short_by[name], worst[name]))
fig = [(0, 2, 0), (3, 5, 1), (6, 8, 2), (9, 11, 3), (4, 7, 4), (1, 4, 5), (1, 4, 6), (1, 4, 7), (7, 10, 8),
       (7, 10, 9), (7, 10, 10)]
print("the instance of figure (c) of Lecture 31: fewest conflicts takes %d, earliest finish %d"
      % (by_rule(fig, RULES["fewest conflicts"]), len(schedule(fig))))

print("\nschedule on n random requests (seed 84): start below 10n, length 1 to 100;\nmedian of 5 runs")
print("%9s %9s %10s %11s" % ("n", "taken", "ms", "ns/request"))
r = Rng(84)
for n in (1000, 10000, 100000, 1000000):
    reqs = []
    for i in range(n):
        st = r.below(10 * n)
        reqs.append((st, st + 1 + r.below(100), i))
    k = len(schedule(reqs))
    t = best_of(5, schedule, reqs)
    print("%9d %9d %10.3f %11.1f" % (n, k, 1e3 * t, 1e9 * t / n))
print()
