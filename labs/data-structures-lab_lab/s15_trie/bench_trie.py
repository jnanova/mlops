"""bench_trie.py: tries measured in Python (Session 15), as bench_trie.c: the nodes and the memory of a trie of
made-up words against a set of the same words, prefix queries against a scan and against a sorted list with bisect,
and autocomplete on the counts of the corpus."""
import bisect
import os
import statistics
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of, peak_memory  # noqa: E402
from rng import Rng  # noqa: E402
from trie import Trie, trie_add, trie_prefix, autocomplete  # noqa: E402

ONS = ["b", "d", "f", "g", "k", "l", "m", "n", "p", "r", "s", "t", "v", "z", "ch", "sh", "th", "tr", "pl", "gr"]
VOW = ["a", "e", "i", "o", "u", "ai", "ou", "ee"]
COD = ["", "", "", "n", "r", "s", "l", "m", "t", "k"]


def make_word(r):
    """A made-up word of one to four syllables, as make_word in bench_trie.c."""
    k = 1 + r.below(4) if r.below(3) else 2
    return "".join(ONS[r.below(20)] + VOW[r.below(8)] for _ in range(k)) + COD[r.below(10)]


def build(words):
    t = Trie()
    for w in words:
        trie_add(t, w, 1)
    return t


print("tries of n made-up words (seed 33), against a set of the same words; bytes measured with tracemalloc, and "
      "for the\nset with the strings themselves (sys.getsizeof), which the trie does not keep")
print("%9s %9s %9s %10s %10s %10s %10s" % ("n added", "distinct", "nodes", "trie bytes", "set bytes", "trie add",
                                           "set add"))
print("%9s %9s %9s %10s %10s %10s %10s" % ("", "words", "", "a word", "a word", "ns a word", "ns a word"))
for n in (1000, 10000, 100000):
    r = Rng(33)
    words = [make_word(r) for _ in range(n)]
    t, tb = peak_memory(build, words)
    s, sb = peak_memory(set, words)
    sb += sum(sys.getsizeof(w) for w in s)
    t1, t2 = best_of(3, build, words), best_of(3, set, words)
    print("%9d %9d %9d %10.1f %10.1f %10.0f %10.0f" % (n, t.words, t.nodes, tb / t.words, sb / len(s), 1e9 * t1 / n,
                                                       1e9 * t2 / n))

a = sorted(s)                                      # the words of the last trie, in a sorted list
print("\nprefix queries on the last trie (%d words): 20 random prefixes of each length, each query making the list of "
      "the\nwords found: the trie, a scan with startswith, and a sorted list with bisect" % t.words)
print("%7s %12s %14s %12s %12s %12s" % ("length", "words found", "nodes visited", "trie us", "scan us", "bisect us"))
print("%7s %12s %14s %12s %12s %12s" % ("", "a query", "a query", "a query", "a query", "a query"))
r = Rng(34)
for length in range(1, 5):
    pre = [make_word(r)[:length] for _ in range(20)]
    t.visits = 0
    found = sum(len(trie_prefix(t, p)) for p in pre)
    visits = t.visits
    assert found == sum(len([w for w in a if w.startswith(p)]) for p in pre)
    assert found == sum(len(a[bisect.bisect_left(a, p):bisect.bisect_left(a, p + "{")]) for p in pre)
    tt = best_of(3, lambda: [trie_prefix(t, p) for p in pre])
    ts = best_of(3, lambda: [[w for w in a if w.startswith(p)] for p in pre])
    tbi = best_of(3, lambda: [a[bisect.bisect_left(a, p):bisect.bisect_left(a, p + "{")] for p in pre])
    print("%7d %12.1f %14.1f %12.0f %12.0f %12.1f" % (length, found / 20, visits / 20, 1e6 * tt / 20, 1e6 * ts / 20,
                                                      1e6 * tbi / 20))
print("(\"{\" is the character after \"z\", so the words that begin with p lie from bisect_left(a, p) to "
      "bisect_left(a, p + \"{\"))")

t = Trie()
with open(os.path.join(HERE, "..", "data", "wordcounts.txt")) as f:
    for line in f:
        w, c = line.split()
        trie_add(t, w, int(c))
print("\nautocomplete on data/wordcounts.txt (%d words, %d nodes): the 5 most frequent words of each prefix" %
      (t.words, t.nodes))
for p in ("ch", "s", "tr", "pla", "z"):
    m = len(trie_prefix(t, p))
    times = []
    for _ in range(5):
        t0 = time.perf_counter()
        best = autocomplete(t, p, 5)
        times.append(time.perf_counter() - t0)
    print("%-4s (%4d words, %6.1f us): %s" % (p, m, 1e6 * statistics.median(times),
                                             ", ".join("%s %d" % wc for wc in best)))
