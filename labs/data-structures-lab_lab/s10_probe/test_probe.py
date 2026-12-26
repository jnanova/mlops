"""test_probe.py: tests of probe.py (Session 10)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from probe import fnv1a, home_slot, ProbeTab, TOMB, pt_find, pt_add, pt_delete  # noqa: E402

t = ProbeTab(8, 0)
same = [k for k in ("a%d" % i for i in range(100)) if home_slot(fnv1a(k), 8) == 0][:3]
check_eq(same[0], "a1", "the first key of slot 0 (the same as test_probe.c)")
for i, k in enumerate(same):
    pt_add(t, k, i + 1)
check_eq([t.slot[i][0] for i in range(3)], same, "three keys in slots 0, 1, 2")
t.probes = 0
check_eq((pt_find(t, same[2]), t.probes), (3, 3), "find the third: 3 probes")
check_eq(pt_delete(t, same[1]), True, "delete the middle one")
check(t.slot[1] is TOMB, "a tombstone in slot 1")
check_eq((pt_find(t, same[2]), pt_find(t, same[1]), pt_delete(t, same[1])), (3, None, False), "after the delete")
check_eq((t.n, t.used), (2, 3), "n and used")
pt_add(t, same[1], 5)
check_eq((t.slot[1][0], t.used, pt_find(t, same[1])), (same[1], 3, 5), "the tombstone reused")

# 30000 random adds, deletes and finds of k0 .. k999 (the same as test_probe.c)
t, ref, r, bad = ProbeTab(8, 0.5), {}, Rng(10), 0
for i in range(30000):
    op, k = r.below(3), "k%d" % r.below(1000)
    if op == 0:
        ref[k] = ref.get(k, 0) + 1
        bad += pt_add(t, k) != ref[k]
    elif op == 1:
        bad += pt_delete(t, k) != (k in ref)
        ref.pop(k, None)
    else:
        bad += pt_find(t, k) != ref.get(k)
    bad += t.used > 0.5 * t.m
check_eq(bad, 0, "disagreements with a dict")
check_eq((t.n, t.m, t.resizes), (len(ref), 2048, 8), "keys, slots and resizes (the same as probe.c)")
report("test_probe.py")
