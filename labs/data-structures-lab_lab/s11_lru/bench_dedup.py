"""bench_dedup.py: the measurements of bench_dedup.c with dedup.py (the same counts) (Session 11)."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from dedup import dedup, Bloom, bloom_add, bloom_test  # noqa: E402

docs = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "docs.txt")).read().split("\n")[:-1]
st = {}
kept = sum(dedup(docs, st))
t = best_of(3, dedup, docs)
ts = best_of(3, lambda d: len(set(d)), docs)
print("docs.txt: %d documents, %d kept, %d duplicates removed, %d text comparisons" % (len(docs), kept,
                                                                                         len(docs) - kept, st["compares"]))
print("time: dedup %.0f microseconds, len(set(docs)) %.0f microseconds" % (1e6 * t, 1e6 * ts))
print()
n_in, n_out = 10000, 100000
print("Bloom filter of %d strings, tested with %d others" % (n_in, n_out))
print("%12s %3s %12s %12s" % ("bits/string", "k", "false pos.", "predicted"))
for bits in (4, 6, 8, 10, 12, 16):
    k = round(bits * math.log(2))
    b = Bloom(bits * n_in, k)
    for i in range(n_in):
        bloom_add(b, "in%d" % i)
    fp = sum(bloom_test(b, "out%d" % i) for i in range(n_out))
    print("%12d %3d %11.2f%% %11.2f%%" % (bits, k, 100 * fp / n_out, 100 * (1 - math.exp(-k / bits)) ** k))
