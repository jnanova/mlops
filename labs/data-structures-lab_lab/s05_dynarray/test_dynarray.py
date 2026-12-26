"""test_dynarray.py: tests of dynarray.py (Session 5)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, raises, report  # noqa: E402
from rng import Rng  # noqa: E402
from dynarray import DynArray, da_get, da_set, da_push, da_pop  # noqa: E402

d = DynArray("double")
raises(IndexError, da_pop, d)
for i in range(1, 1001):
    da_push(d, i)
check_eq((d.n, d.cap, d.grows, d.copies), (1000, 1024, 11, 1023), "n, cap, grows, copies after 1000 pushes")
check_eq(da_get(d, 999), 1000, "last element")
raises(IndexError, da_get, d, 1000)
raises(IndexError, da_get, d, -1)
da_set(d, 0, 42)
check_eq(da_get(d, 0), 42, "set then get")
for _ in range(744):
    x = da_pop(d)
check_eq((x, d.n, d.cap), (257, 256, 512), "after 744 pops: halved at n = cap/4")

d = DynArray("add", 100)
for i in range(1, 1001):
    da_push(d, i)
check_eq((d.cap, d.grows, d.copies), (1000, 10, 4500), "growth by adding 100")

# 20000 random operations, compared with a Python list (the same operations as test_dynarray.c)
d, ref, r, bad = DynArray("double"), [], Rng(5), 0
for t in range(20000):
    op, v = r.below(10), r.below(1000)
    if op < 6:
        da_push(d, v)
        ref.append(v)
    elif op < 8:
        if not ref:
            try:
                da_pop(d)
                bad += 1
            except IndexError:
                pass
        else:
            bad += da_pop(d) != ref.pop()
    elif ref:
        i = r.below(len(ref))
        da_set(d, i, v)
        ref[i] = v
        r.below(len(ref))                  # the C test reads a random element here: keep the generators in step
bad += [da_get(d, i) for i in range(d.n)] != ref
check_eq(bad, 0, "disagreements with a list")
check_eq(d.grows, 14, "changes of capacity (the same as dynarray.c)")
report("test_dynarray.py")
