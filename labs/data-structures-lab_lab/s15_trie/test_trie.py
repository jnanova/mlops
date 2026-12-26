"""test_trie.py: tests of trie.py (Session 15). The random test uses the same seed as test_trie.c and must count the
same nodes and visits."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from trie import Trie, trie_add, trie_count, trie_prefix, autocomplete  # noqa: E402

t = Trie()
for w, c in (("to", 5), ("tea", 3), ("ted", 7), ("ten", 3), ("i", 9), ("in", 4), ("inn", 1)):
    check_eq(trie_add(t, w, c), 1, "add %s" % w)
check_eq((t.nodes, t.words), (10, 7), "nodes and words")
check_eq(trie_add(t, "tea", 2), 0, "add a word that is there")
check_eq([trie_count(t, w) for w in ("tea", "inn", "te", "tex")], [5, 1, 0, 0], "counts")
check_eq([trie_add(t, "Tea"), trie_add(t, ""), trie_add(t, "abcdefghijklmnopqrstuvwxyzabcdef"), trie_add(t, "tin", 0)],
         [-1, -1, -1, -1], "words that are not valid, and a count of 0")
check_eq((t.nodes, t.words), (10, 7), "nodes and words after them")
t.visits = 0
check_eq(trie_prefix(t, "te", 10), [("tea", 5), ("ted", 7), ("ten", 3)], "prefix te")
check_eq(t.visits, 4, "visits of prefix te")
check_eq([w for w, _ in trie_prefix(t, "")], ["i", "in", "inn", "tea", "ted", "ten", "to"], "every word, in order")
check_eq(trie_prefix(t, "", 2), [("i", 9), ("in", 4)], "at most 2")
check_eq((trie_prefix(t, "x"), trie_prefix(t, "tex"), trie_prefix(t, "T")), ([], [], []), "prefixes of no word")
check_eq(autocomplete(t, "te", 2), [("ted", 7), ("tea", 5)], "autocomplete te")
check_eq(autocomplete(t, "", 3), [("i", 9), ("ted", 7), ("tea", 5)], "autocomplete: tea before to")
check_eq([w for w, _ in autocomplete(t, "t", 10)], ["ted", "tea", "to", "ten"], "autocomplete t")
check_eq(autocomplete(t, "q", 3), [], "autocomplete q")

# 3000 random words of the letters a, b, c, one to six letters long, with counts 1 to 5 (seed 32), against a dict
t, r, model, bad = Trie(), Rng(32), {}, 0
for s in range(3000):
    n = 1 + r.below(6)
    x = "".join("abc"[r.below(3)] for _ in range(n))
    k = 1 + r.below(5)
    bad += trie_add(t, x, k) != (x not in model)
    model[x] = model.get(x, 0) + k
bad += sum(trie_count(t, x) != c for x, c in model.items())
check_eq(t.words, len(model), "distinct words")
t.visits = 0
for p in ["", "a", "b", "c", "aa", "ab", "ac", "ba", "bb", "bc", "ca", "cb", "cc"]:
    sel = sorted((x, c) for x, c in model.items() if x.startswith(p))
    bad += trie_prefix(t, p, 4000) != sel
    bad += autocomplete(t, p, 5) != sorted(sel, key=lambda xc: (-xc[1], xc[0]))[:5]
check_eq((bad, t.nodes, t.visits), (0, 740, 4430), "random test (the same counts as test_trie.c)")
report("test_trie.py")
