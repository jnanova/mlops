"""bench_review.py: two of the practice tasks measured in Python (Session 12), as bench_review.c: two numbers with a
given sum by a dict and by trying every pair, and the moves of a queue made of two stacks."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from review import two_sum, TSQueue, tq_join, tq_leave, tq_size  # noqa: E402


def every_pair(a, target):
    for j in range(1, len(a)):
        x = a[j]
        for i in range(j):
            if a[i] + x == target:
                return i, j
    return None


print("two numbers with a given sum, when no pair has it (n even values, an odd target)")
print("%8s %10s %7s %16s %7s" % ("n", "dict (ms)", "ratio", "every pair (ms)", "ratio"))
pm = pe = None
n = 500
while n <= 1024000:                         # every pair only up to 4000: at 1024000 it would take hours
    r = Rng(17)
    a = [2 * r.below(1000000000) - 1000000000 for _ in range(n)]
    tm = best_of(5, two_sum, a, 1)
    te = best_of(3, every_pair, a, 1) if n <= 4000 else None
    print("%8d %10.3f %7s %16s %7s" % (n, 1e3 * tm, "%.2f" % (tm / pm) if pm else "",
                                       "%.1f" % (1e3 * te) if te else "-",
                                       "%.2f" % (te / pe) if te and pe else ""))
    pm, pe, n = tm, te, 2 * n

OPS = 1000000
ORDERS = ["join, leave, join, leave, ...", "random: 60% joins, 40% leaves", "all the joins, then all the leaves"]


def make_order(order):
    """The order of the operations, made before the timing: True is a join."""
    join, size, r = [], 0, Rng(16)
    for t in range(OPS):
        j = t % 2 == 0 if order == 0 else (size == 0 or r.below(10) < 6) if order == 1 else t < OPS // 2
        join.append(j)
        size += 1 if j else -1
    return join


def run_queue(join):
    q = TSQueue()
    for t, j in enumerate(join):
        if j:
            tq_join(q, t)
        else:
            tq_leave(q)
    return q


print()
print("a queue made of two stacks, %d operations" % OPS)
print("%-36s %8s %14s %16s %8s" % ("order", "joins", "moves a join", "most in 1 leave", "ns/op"))
for order in range(3):
    join = make_order(order)
    t = best_of(3, run_queue, join)
    q = run_queue(join)
    print("%-36s %8d %14.3f %16d %8.1f" % (ORDERS[order], sum(join), q.moves / sum(join), q.max_moves, 1e9 * t / OPS))
