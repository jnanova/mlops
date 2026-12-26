"""test_chain.py: tests of chain.py (Session 9)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from chain import fnv1a, byte_sum, ChainTab, ct_find, ct_add, ct_chain_lengths  # noqa: E402

check_eq((fnv1a(""), fnv1a("a"), fnv1a("foobar")), (14695981039346656037, 0xaf63dc4c8601ec8c, 0x85944171f73967e8),
         "fnv1a test values")
check_eq((byte_sum("ab"), byte_sum("ba")), (195, 195), "byte_sum")

t = ChainTab(4)
check(ct_find(t, "cat") is None, "not there yet")
check_eq([ct_add(t, "cat"), ct_add(t, "dog"), ct_add(t, "cat", 2)], [1, 1, 3], "counts")
check_eq((ct_find(t, "cat"), ct_find(t, "ca"), t.n), (3, None, 2), "find")
for i in range(3):
    ct_add(t, "k%d" % i)
check_eq((t.m, t.resizes, ct_find(t, "cat")), (8, 1, 3), "grown to 8 buckets")
hist, longest = ct_chain_lengths(t, 3)
check_eq(sum(j * h for j, h in enumerate(hist)), 5, "every key in one chain")

# 20000 random keys k0 .. k4999, compared with a dict (the same keys as test_chain.c)
t, ref, r = ChainTab(1), {}, Rng(9)
bad = 0
for i in range(20000):
    key = "k%d" % r.below(5000)
    ref[key] = ref.get(key, 0) + 1
    bad += ct_add(t, key) != ref[key]
bad += sum(ct_find(t, k) != v for k, v in ref.items())
bad += sum(ct_find(t, "k%d" % k) is not None for k in range(5000) if "k%d" % k not in ref)
check_eq(bad, 0, "disagreements with a dict")
check_eq((t.n, t.m), (len(ref), 8192), "keys and buckets (the same as chain.c)")
report("test_chain.py")
