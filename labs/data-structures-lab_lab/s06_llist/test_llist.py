"""test_llist.py: tests of llist.py (Session 6)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, raises, report  # noqa: E402
from rng import Rng  # noqa: E402
from llist import (SList, sl_push, sl_pop, sl_find, sl_delete, sl_reverse, sl_values,  # noqa: E402
                   DList, dl_insert_after, dl_remove, dl_values)

l = SList()
raises(IndexError, sl_pop, l)
for i in range(1, 6):
    sl_push(l, i)
check_eq(sl_values(l), [5, 4, 3, 2, 1], "after five pushes")
check(sl_find(l, 3) is not None and sl_find(l, 3).val == 3, "find 3")
check(sl_find(l, 9) is None, "find 9")
check_eq([sl_delete(l, x) for x in (5, 3, 1, 9)], [True, True, True, False], "delete head, middle, last, absent")
check_eq((sl_values(l), l.n), ([4, 2], 2), "after the deletions")
for i in range(6, 10):
    sl_push(l, i)
sl_reverse(l)
check_eq(sl_values(l), [2, 4, 6, 7, 8, 9], "reversed")
check_eq(sl_pop(l), 2, "pop after reverse")
e = SList()
sl_reverse(e)
check_eq(sl_values(e), [], "reverse an empty list")
sl_push(e, 1)
sl_reverse(e)
check_eq(sl_values(e), [1], "reverse one node")

d = DList()
for i in range(1, 4):
    dl_insert_after(d, d.sent.prev, i)
dl_insert_after(d, d.sent, 0)
check_eq((dl_values(d), dl_values(d, True)), ([0, 1, 2, 3], [3, 2, 1, 0]), "forwards and backwards")
dl_remove(d, d.sent.next.next)
dl_remove(d, d.sent.next)
dl_remove(d, d.sent.prev)
check_eq((dl_values(d), dl_values(d, True), d.n), ([2], [2], 1), "after three removals")
dl_remove(d, d.sent.next)
check(d.sent.next is d.sent and d.sent.prev is d.sent, "empty again")

# 5000 random insertions and removals, compared with a list (the same operations as test_llist.c)
r, ref = Rng(6), []
for t in range(5000):
    op = r.below(3)
    if op < 2 or not ref:
        k, v = r.below(len(ref) + 1), r.below(100)
        p = d.sent
        for _ in range(k):
            p = p.next
        dl_insert_after(d, p, v)
        ref.insert(k, v)
    else:
        k = r.below(len(ref))
        p = d.sent.next
        for _ in range(k):
            p = p.next
        dl_remove(d, p)
        del ref[k]
check_eq(dl_values(d), ref, "forwards, after 5000 operations")
check_eq(dl_values(d, True), ref[::-1], "backwards, after 5000 operations")
check_eq((d.n, len(ref)), (1700, 1700), "length (the same as llist.c)")
report("test_llist.py")
