"""test_deque.py: tests of deque.py (Session 8)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, raises, report  # noqa: E402
from rng import Rng  # noqa: E402
from deque import (Deque, dq_get, dq_push_back, dq_push_front, dq_pop_front, dq_pop_back,  # noqa: E402
                   window_max, window_max_direct)

d = Deque()
raises(IndexError, dq_pop_front, d)
for i in (1, 2, 3):
    dq_push_back(d, i)
check_eq(dq_pop_front(d), 1, "pop_front")
dq_push_back(d, 4)
dq_push_back(d, 5)
check_eq((d.cap, d.head, d.buf[0]), (4, 1, 5), "wrapped round")
dq_push_back(d, 6)
check_eq((d.cap, d.head, d.buf[:4]), (8, 0, [2, 3, 4, 5]), "grown and unrolled")
dq_push_front(d, 1)
check_eq((d.head, [dq_get(d, i) for i in range(d.n)]), (7, [1, 2, 3, 4, 5, 6]), "push_front goes round to 7")
check_eq(dq_pop_back(d), 6, "pop_back")

# 20000 random operations at both ends, compared with a list (the same as test_deque.c)
d, ref, r, bad = Deque(), [], Rng(8), 0
for t in range(20000):
    op, v = r.below(4), r.below(1000)
    if op == 0:
        dq_push_back(d, v)
        ref.append(v)
    elif op == 1:
        dq_push_front(d, v)
        ref.insert(0, v)
    else:
        try:
            x = dq_pop_front(d) if op == 2 else dq_pop_back(d)
            bad += not ref or x != (ref.pop(0) if op == 2 else ref.pop())
        except IndexError:
            bad += bool(ref)
check_eq(bad, 0, "disagreements with a list")
check_eq([dq_get(d, i) for i in range(d.n)], ref, "contents after 20000 operations")
check_eq(d.grows, 7, "grows (the same as deque.c)")

a = [1, 3, -1, -3, 5, 3, 6, 7]
st = {}
check_eq(window_max(a, 3, st), [3, 3, 5, 5, 6, 7], "window_max, k = 3")
check_eq(st["ops"], 15, "deque operations (the same as deque.c)")
check_eq((window_max(a, 1), window_max(a, 8)), (a, [7]), "k = 1 and k = n")
r, bad, most = Rng(18), 0, 0
for t in range(100):
    n = 1 + r.below(5000)
    k = 1 + r.below(n)
    b = [r.below(100) for _ in range(n)]
    st = {}
    bad += window_max(b, k, st) != window_max_direct(b, k)
    most += st["ops"] > 2 * n
check_eq((bad, most), (0, 0), "agrees with the direct method, within 2n operations")
report("test_deque.py")
