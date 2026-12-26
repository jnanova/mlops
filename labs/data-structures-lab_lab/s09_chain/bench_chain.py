"""bench_chain.py: counting the words of the corpus with chain.py (the same counts as bench_chain.c), the lengths of
the chains, a poor hash, and our table against dict (Session 9)."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of, peak_memory  # noqa: E402
from chain import fnv1a, byte_sum, ChainTab, ct_add, ct_find, ct_chain_lengths  # noqa: E402

text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "corpus.txt")).read()
words = text.split()


def count(hash):
    t = ChainTab(8, hash)
    for w in words:
        ct_add(t, w)
    return t


t1 = best_of(3, count, fnv1a)
t = count(fnv1a)
print("corpus: %d words, %d distinct, %d buckets (load %.2f), %d resizes, %.2f compares a word"
      % (len(words), t.n, t.m, t.n / t.m, t.resizes, t.compares / len(words)))
pairs = sorted((p for chain in t.bucket for p in chain), key=lambda p: (-p[1], p[0]))
print("most frequent: " + ", ".join("%s %d" % (k, c) for k, c in pairs[:5]))
hist, longest = ct_chain_lengths(t, 5)
a = t.n / t.m
pred = [t.m * math.exp(-a) * a ** j / math.factorial(j) for j in range(5)]
pred.append(t.m - sum(pred))
print()
for j in range(6):
    print("  length %d%s %6d   predicted %8.1f" % (j, "+" if j == 5 else " ", hist[j], pred[j]))
print("  longest chain: %d" % longest)

t2 = best_of(3, count, byte_sum)
bad = count(byte_sum)
print()
print("hash   time (ms)   compares a word   longest chain")
print("fnv1a %10.1f %17.2f %15d" % (1e3 * t1, t.compares / len(words), longest))
print("sum   %10.1f %17.2f %15d" % (1e3 * t2, bad.compares / len(words), ct_chain_lengths(bad, 5)[1]))


def fill_ours(keys):
    t = ChainTab(8)
    for k in keys:
        ct_add(t, k)
    return t


def fill_dict(keys):
    d = {}
    for k in keys:
        d[k] = d.get(k, 0) + 1
    return d


print()
print("%9s %13s %13s %15s %15s" % ("keys", "ours add ns", "dict add ns", "ours bytes/key", "dict bytes/key"))
# TODO 9.10: For n = 10^4, 10^5, 10^6 time both fills of the keys "key0" .. and measure their memory per key
