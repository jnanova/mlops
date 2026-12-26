"""test_sched.py: tests of sched.py (Session 21). The random tests use the same seeds as test_sched.c and must
find the same totals."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from sched import schedule, schedule_brute  # noqa: E402


def compatible(reqs, ids):
    """The requests with these ids (ids index reqs) are in order of time and pairwise compatible."""
    return all(reqs[ids[i]][0] >= reqs[ids[i - 1]][1] for i in range(1, len(ids)))


# the eleven requests a to k of Lecture 31 (and of CLRS): earliest finish takes a, d, h and k
s, f = [1, 3, 0, 5, 3, 5, 6, 7, 8, 2, 12], [4, 5, 6, 7, 9, 9, 10, 11, 12, 14, 16]
reqs = [(s[i], f[i], i) for i in range(11)]
check_eq(schedule(reqs), [0, 3, 7, 10], "the lecture's eleven requests")
check_eq(schedule_brute(reqs), 4, "the search on them")

# no requests; one; five equal ones; three back to back; one long request over three short ones
check_eq(schedule([]), [], "no requests")
check_eq(schedule([(5, 9, 0)]), [0], "one request")
check_eq(schedule([(0, 10, i) for i in range(5)]), [0], "five equal requests")
check_eq(schedule([(i, i + 1, i) for i in range(3)]), [0, 1, 2], "back to back")
check_eq(schedule([(0, 30, 0)] + [(10 * i - 9, 10 * i - 1, i) for i in range(1, 4)]), [1, 2, 3], "long and short")

# 300 random sets of 1 to 14 requests (seed 80): the schedule is compatible and as large as the search finds
r, total, bad = Rng(80), 0, 0
for t in range(300):
    n = 1 + r.below(14)
    reqs = []
    for i in range(n):
        st = r.below(40)
        reqs.append((st, st + 1 + r.below(12), i))
    got = schedule(reqs)
    if not compatible(reqs, got) or len(got) != schedule_brute(reqs):
        bad += 1
    total += len(got)
check_eq((bad, total), (0, 1164), "300 random sets")
report("test_sched")
