"""show_hmm.py (Lab 7): an HMM tagger trained on the English Web Treebank and on the Telugu treebank: its two
settings, accuracy on known and unknown words, its usual mistakes, a Viterbi trellis drawn out; the HMM as a
language model; and the direction and length of the arcs of English and Telugu dependency trees."""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import hmm as H  # noqa: E402
import labplot  # noqa: E402
import nlp  # noqa: E402

labplot.setup()
tr = H.read_conllu(nlp.conllu_path("en_ewt-ud-train.conllu.gz"))
dv = H.read_conllu(nlp.conllu_path("en_ewt-ud-dev.conllu.gz"))
print("English Web Treebank: %d training sentences (%d words), %d development sentences (%d words)" % (
    len(tr), sum(map(len, tr)), len(dv), sum(map(len, dv))))
print("the 17 universal tags, by frequency: %s" % ", ".join("%s %d" % x for x in collections.Counter(
    t for s in tr for _, t, _ in s).most_common()))


def tag_all(m, sents):
    g, p, k = [], [], []
    for s in sents:
        w = [x[0] for x in s]
        g += [x[1] for x in s]
        p += H.viterbi(m, w)
        k += [m.known(x) for x in w]
    return g, p, k


# 1. The baseline: each word's most frequent tag; NOUN for a word never seen
by_word = collections.defaultdict(collections.Counter)
for s in tr:
    for w, t, _ in s:
        by_word[w][t] += 1
g = [t for s in dv for _, t, _ in s]
p = [by_word[w].most_common(1)[0][0] if w in by_word else "NOUN" for s in dv for w, _, _ in s]
print("\nthe most frequent tag of each word (NOUN if unseen): accuracy %.4f" % np.mean(np.array(g) == np.array(p)))

# 2. The HMM's two settings
print("\nHMM accuracy on the development set (all / known words / unknown words)")
best = None
for mc in (1, 2, 3):
    for alpha in (0.01, 0.1, 1.0):
        m = H.HMM().train(tr, alpha, mc)
        acc = H.accuracy(*tag_all(m, dv))
        print("  min_count %d, alpha %-5g %.4f / %.4f / %.4f" % (mc, alpha, *acc))
        if best is None or acc[0] > best[0][0]:
            best = (acc, mc, alpha)
(acc, mc, alpha) = best
m = H.HMM().train(tr, alpha, mc)
g, p, k = tag_all(m, dv)
print("chosen: min_count %d, alpha %g; %.1f%% of the development words are unknown" % (mc, alpha,
                                                                                    100 * (1 - np.mean(k))))
conf = collections.Counter((a, b) for a, b in zip(g, p) if a != b)
print("the most frequent mistakes (true -> predicted): %s" % ", ".join("%s->%s %d" % (a, b, n)
                                                                       for (a, b), n in conf.most_common(8)))

# 3. A trellis
words = "I saw her duck near the bank".split()
T = len(m.tags)
v = np.zeros((len(words), T))
back = np.zeros((len(words), T), dtype=int)
v[0] = m.trans[T, :T] + m.emit(words[0])
for t in range(1, len(words)):
    s = v[t - 1][:, None] + m.trans[:T, :T]
    back[t], v[t] = s.argmax(0), s.max(0) + m.emit(words[t])
path = H.viterbi(m, words)
print("\n%s: %s" % (" ".join(words), " ".join(path)))
show = [t for t in ("NOUN", "VERB", "PRON", "DET", "ADP", "ADJ", "PROPN", "ADV")]
rows = [m.tags.index(t) for t in show]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
V = v[:, rows].T
V = V - V.max(0, keepdims=True)
im = ax.imshow(np.maximum(V, -25), cmap="Blues_r", aspect="auto", vmin=-25, vmax=0)
ax.plot(range(len(words)), [show.index(t) if t in show else np.nan for t in path], "o-", color=labplot.PALETTE[3],
        lw=2, label="the Viterbi path")
ax.set_xticks(range(len(words)))
ax.set_xticklabels(words)
ax.set_yticks(range(len(show)))
ax.set_yticklabels(show)
ax.grid(False)
ax.set_title("Viterbi: best log probability of each tag at each word, minus the column's best")
fig.colorbar(im, ax=ax, shrink=0.8, label="log probability (cut at -25)")
ax.legend(loc="lower left", fontsize=8)
print(labplot.save(fig, "lab07_viterbi"))

# 4. The HMM as a language model
rng = random.Random(0)
ok, mixed = [], []
for s in dv[:500]:
    w = [x[0] for x in s]
    sh = w[:]
    rng.shuffle(sh)
    ok.append(H.forward(m, w) / len(w))
    mixed.append(H.forward(m, sh) / len(w))
print("\nlog P per word, by the forward algorithm, 500 development sentences: as written %.3f; with their words "
      "shuffled %.3f; the written order wins in %d of 500" % (np.mean(ok), np.mean(mixed),
                                                             sum(a > b for a, b in zip(ok, mixed))))

# 5. Telugu
te_tr = H.read_conllu(nlp.conllu_path("te_mtg-ud-train.conllu.gz"))
te_te = H.read_conllu(nlp.conllu_path("te_mtg-ud-test.conllu.gz"))
mt = H.HMM().train(te_tr, 0.1, 2)
a = H.accuracy(*tag_all(mt, te_te))
_, _, kt = tag_all(mt, te_te)
print("\nTelugu (MTG): %d training sentences of %.1f words on average; on the test sentences %.4f / %.4f / %.4f; "
      "%.1f%% of the words never seen" % (len(te_tr), np.mean([len(s) for s in te_tr]), *a, 100 * (1 - np.mean(kt))))

# 6. Arcs of the dependency trees (punctuation left out)
hi = H.read_conllu(nlp.conllu_path("hi_pud-ud-test.conllu.gz"))
print("\n%-16s %12s %16s %18s" % ("", "projective", "head after dep.", "mean arc length"))
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for (name, sents), c in zip((("English (EWT)", tr), ("Hindi (PUD)", hi), ("Telugu (MTG)", te_tr)), labplot.PALETTE):
    d = np.array([h - i for s in sents for i, (_, t, h) in enumerate(s, 1) if h != 0 and t != "PUNCT"])
    proj = np.mean([H.is_projective([x[2] for x in s]) for s in sents])
    print("%-16s %12.3f %16.3f %18.2f" % (name, proj, np.mean(d > 0), np.mean(np.abs(d))))
    bins = np.arange(-10.5, 11.5)
    ax.hist(np.clip(d, -10, 10), bins=bins, density=True, histtype="step", lw=2, color=c, label=name)
ax.set_xlabel("position of the head minus position of the dependent (cut at 10; no punctuation)")
ax.set_ylabel("share of arcs")
ax.set_title("Where the head is: before and after in English, last in Telugu")
ax.legend()
print(labplot.save(fig, "lab07_arcs"))
