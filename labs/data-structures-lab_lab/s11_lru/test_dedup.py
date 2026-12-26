"""test_dedup.py: tests of dedup.py (Session 11)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check_eq, report  # noqa: E402
from dedup import dedup, Bloom, bloom_add, bloom_test  # noqa: E402

st = {}
check_eq(dedup(["a b", "c", "a b", "", "c", "a  b"], st), [True, True, False, True, False, True], "keep")
check_eq(st["compares"], 2, "text comparisons")
docs = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "docs.txt")).read().split("\n")[:-1]
check_eq((len(docs), sum(dedup(docs)), len(set(docs))), (2000, 1704, 1704), "docs.txt: kept, and as a set")

b = Bloom(8000, 6)
for i in range(1000):
    bloom_add(b, "in%d" % i)
check_eq(sum(not bloom_test(b, "in%d" % i) for i in range(1000)), 0, "false negatives")
check_eq(sum(bloom_test(b, "out%d" % i) for i in range(10000)), 197, "false positives (the same as test_dedup.c)")
report("test_dedup.py")
