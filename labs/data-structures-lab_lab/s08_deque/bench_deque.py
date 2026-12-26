"""bench_deque.py: queues in Python (our Deque, collections.deque and a list), and the sliding-window maximum
(Session 8)."""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from deque import Deque, dq_push_back, dq_pop_front, window_max, window_max_direct  # noqa: E402


def our_queue(n):
    d = Deque()
    for i in range(n):
        dq_push_back(d, i)
    for i in range(n):
        dq_pop_front(d)


def lib_queue(n):
    d = deque()
    for i in range(n):
        d.append(i)
    for i in range(n):
        d.popleft()


# TODO 8.9: Write list_queue(n): the same n appends and n removals from the front, with a list and pop(0)
def list_queue(n):
    pass


print("a queue: n joins, then n leaves (ms)")
print("%7s %10s %18s %12s" % ("n", "our Deque", "collections.deque", "list.pop(0)"))
for n in (20000, 40000, 80000, 160000):
    print("%7d %10.1f %18.1f %12.1f" % (n, 1e3 * best_of(3, our_queue, n), 1e3 * best_of(3, lib_queue, n),
                                       1e3 * best_of(3, list_queue, n)))

n, r, x, a = 200000, Rng(3), 0, []
for i in range(n):
    x += r.below(21) - 10
    a.append(x)
print()
print("sliding-window maximum, n = %d readings" % n)
print("%7s %12s %12s" % ("k", "deque (ms)", "direct (ms)"))
for k in (10, 100, 1000):
    print("%7d %12.1f %12.1f" % (k, 1e3 * best_of(3, window_max, a, k), 1e3 * best_of(3, window_max_direct, a, k)))
