"""test_lru.py: tests of lru.py (Session 11)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from lru import Lru, lru_access, lru_keys  # noqa: E402

c = Lru(2)
check_eq([lru_access(c, k) for k in "abacbca"], [False, False, True, False, False, True, False], "hits and misses")
check_eq((lru_keys(c), c.hits, c.misses), (["a", "c"], 2, 5), "order and counts")

# 20000 requests for k0 .. k199 with a cache of 50, against a plain list (the same requests as test_lru.c)
c, ref, r, refhits = Lru(50), [], Rng(11), 0
for t in range(20000):
    key = "k%d" % r.below(200)
    lru_access(c, key)
    if key in ref:
        refhits += 1
        ref.remove(key)
    elif len(ref) == 50:
        ref.pop()
    ref.insert(0, key)
check_eq((c.hits, refhits), (5000, 5000), "hits (the same as test_lru.c)")
check_eq(lru_keys(c), ref, "order of the keys")
report("test_lru.py")
