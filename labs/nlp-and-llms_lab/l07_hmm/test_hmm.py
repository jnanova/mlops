"""Tests of hmm.py (Lab 7). Run: make test (or python3 test_hmm.py)."""
import gzip
import itertools
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import hmm as H  # noqa: E402

# 7.1
conllu = """# sent_id = 1
# text = I don't eat fish.
1\tI\tI\tPRON\tPRP\t_\t4\tnsubj\t_\t_
2-3\tdon't\t_\t_\t_\t_\t_\t_\t_\t_
2\tdo\tdo\tAUX\tVBP\t_\t4\taux\t_\t_
3\tn't\tnot\tPART\tRB\t_\t4\tadvmod\t_\t_
4\teat\teat\tVERB\tVB\t_\t0\troot\t_\t_
4.1\tate\teat\tVERB\tVBD\t_\t_\t_\t_\t_
5\tfish\tfish\tNOUN\tNN\t_\t4\tobj\t_\tSpaceAfter=No
6\t.\t.\tPUNCT\t.\t_\t4\tpunct\t_\t_

1\tFish\tfish\tNOUN\tNN\t_\t2\tnsubj\t_\t_
2\tswim\tswim\tVERB\tVBP\t_\t0\troot\t_\t_
"""
d = tempfile.mkdtemp()
p = os.path.join(d, "t.conllu.gz")
with gzip.open(p, "wt", encoding="utf-8") as f:
    f.write(conllu)
sents = H.read_conllu(p)
check_eq(len(sents), 2, "two sentences (the last has no blank line after it)")
check_eq(sents[0], [("I", "PRON", 4), ("do", "AUX", 4), ("n't", "PART", 4), ("eat", "VERB", 0), ("fish", "NOUN", 4),
                    (".", "PUNCT", 4)], "multiword and empty nodes skipped, heads as ints")

# 7.2
for w, s in [("1990s", "<num>"), ("Delhi", "<cap>"), ("cooking", "<-ing>"), ("baked", "<-ed>"), ("quickly", "<-ly>"),
             ("pickles", "<-s>"), ("gas", "<unk>"), ("well-to-do", "<hyph>"), ("xyz", "<unk>")]:
    check_eq(H.signature(w), s, "the signature of %s" % w)

# 7.3
toy = [[("the", "DET", 0), ("fish", "NOUN", 0)], [("fish", "VERB", 0), ("the", "DET", 0), ("fish", "NOUN", 0)]]
m = H.HMM().train(toy, alpha=1.0, min_count=1)
check_eq(m.tags, ["DET", "NOUN", "VERB"], "the tags, sorted")
check_eq(m.vocab, ["fish", "the"] + H.HMM.SIGNATURES, "the words, then the signatures")
check(abs(m.trans[3, m.ti["DET"]] - math.log((1 + 1) / (2 + 4))) < 1e-12,
      "P(DET | <s>) with add-one over 3 tags and END")
check(abs(m.trans[m.ti["NOUN"], 3] - math.log((2 + 1) / (2 + 4))) < 1e-12, "P(END | NOUN)")
check(abs(m.emis[m.ti["NOUN"], m.wi["fish"]] - math.log((2 + 1) / (2 + 10))) < 1e-12, "P(fish | NOUN), 10 entries")
check(np.allclose(np.exp(m.trans).sum(1), 1) and np.allclose(np.exp(m.emis).sum(1), 1), "every row sums to 1")
m2 = H.HMM().train(toy + [[("Cats", "NOUN", 0)]], alpha=1.0, min_count=2)
check("Cats" not in m2.vocab and np.exp(m2.emit("Dogs")).max() > np.exp(m2.emit("zzz")).max(),
      "a word seen once trains its signature")

# 7.4, 7.5: against every tag sequence
rng = np.random.default_rng(0)
m3 = H.HMM()
m3.tags, m3.vocab = ["A", "B", "C"], ["x", "y"] + H.HMM.SIGNATURES
m3.ti = {t: i for i, t in enumerate(m3.tags)}
m3.wi = {w: i for i, w in enumerate(m3.vocab)}
P = rng.random((4, 4))
m3.trans = np.log(P / P.sum(1, keepdims=True))
E = rng.random((3, len(m3.vocab)))
m3.emis = np.log(E / E.sum(1, keepdims=True))
for words in (["x"], ["x", "y", "y", "x"], ["y", "zz", "x"]):
    def score(seq):
        s, prev = 0.0, 3
        for w, t in zip(words, seq):
            s += m3.trans[prev, t] + m3.emit(w)[t]
            prev = t
        return s + m3.trans[prev, 3]
    alls = list(itertools.product(range(3), repeat=len(words)))
    best = max(alls, key=score)
    check_eq(H.viterbi(m3, words), [m3.tags[t] for t in best], "Viterbi = the best of all %d sequences" % len(alls))
    tot = math.log(sum(math.exp(score(s)) for s in alls))
    check(abs(H.forward(m3, words) - tot) < 1e-9, "forward = the log of the sum over all sequences")

# 7.6
a = H.accuracy(["N", "V", "N", "D"], ["N", "N", "N", "D"], [True, True, False, False])
check(a == (0.75, 0.5, 1.0), "accuracy: all, known, unknown")
check(math.isnan(H.accuracy(["N"], ["N"], [True])[2]), "no unknown tokens: nan")

# 7.7
check(H.is_projective([2, 0, 2]), "a small projective tree")
check(not H.is_projective([3, 4, 0, 3]), "arcs 1-3 and 2-4 cross")
check(H.is_projective([0]), "one word")

report("test_hmm")
