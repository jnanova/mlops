"""show_vectors.py (Lab 4): word vectors from 17 books: PPMI and the SVD against word2vec's skip-gram with negative
sampling; nearest neighbours; a test of word groups and of analogies; a map of the vectors; and the picture of
men and women that the books leave in them."""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import labplot  # noqa: E402
import nlp  # noqa: E402
import vectors as W  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
names = [b for b in nlp.books() if b != "bible-kjv.txt"]          # the Bible's language would fill the neighbours
words = nlp.book_words(names)
counts_all = collections.Counter(words)
vocab = [w for w, n in counts_all.most_common() if n >= 10]
index = {w: i for i, w in enumerate(vocab)}
ids = np.array([index[w] for w in words if w in index])
counts = np.array([counts_all[w] for w in vocab])
print("17 books (the Bible left out): %d words; %d words seen 10 times or more make the vocabulary; %d of the text"
      % (len(words), len(vocab), len(ids)))

# 1. Three sets of vectors
with nlp.Timer() as t:
    C = W.cooccurrence(ids, len(vocab), window=4)
    E_cnt = W.svd_embed(C, 100)
    P = W.ppmi(C, alpha=0.75)
    E_ppmi = W.svd_embed(P, 100)
print("\ncounts of neighbours within 4 words: %d non-zero of %d; PPMI keeps %d; two SVDs in %.1f s"
      % (C.nnz, len(vocab) ** 2, P.nnz, t.seconds))
kp = W.keep_prob(counts)
print("subsampling keeps %.1f%% of 'the', %.1f%% of 'house', all of 'sugar'" % (100 * kp[index["the"]],
                                                                                100 * kp[index["house"]]))
with nlp.Timer() as t:
    E_sg, losses = W.train_sgns(ids, counts, d=100, window=4, k=5, epochs=3)
print("SGNS: 3 epochs in %.0f s" % t.seconds)
sets = {"SVD of counts": E_cnt, "SVD of PPMI": E_ppmi, "SGNS": E_sg}

# 2. Nearest neighbours
for w in ("bread", "monday", "red", "three", "eyes", "ship"):
    print("\n%s" % w)
    for name, E in sets.items():
        print("    %-14s %s" % (name, ", ".join(x for x, _ in W.nearest(E, vocab, w, 7))))

# 3. Word groups and analogies
groups = {
    "numbers": "two three four five six seven eight nine ten twenty hundred",
    "days": "monday tuesday wednesday thursday friday saturday sunday",
    "colours": "red blue green yellow white black brown purple pink scarlet grey",
    "family": "father mother brother sister son daughter uncle aunt husband wife",
    "body": "head hand hands eye eyes face arm foot feet heart hair mouth nose",
    "food": "bread butter milk cheese meat beef sugar tea wine cake soup",
    "animals": "horse dog cat cow sheep pig bird birds whale fish",
}
groups = {g: [w for w in ws.split() if w in index] for g, ws in groups.items()}
members = [(w, g) for g, ws in groups.items() for w in ws]
pairs = [("father", "mother"), ("son", "daughter"), ("brother", "sister"), ("husband", "wife"), ("uncle", "aunt"),
         ("king", "queen"), ("man", "woman"), ("boy", "girl"), ("he", "she"), ("his", "her"), ("mr", "mrs"),
         ("sir", "madam"), ("men", "women"), ("gentleman", "lady")]
pairs = [(a, b) for a, b in pairs if a in index and b in index]
questions = [(a, b, c, d) for a, b in pairs for c, d in pairs if (a, b) != (c, d)]
print("\nthe test: %d words in %d groups (is the nearest of the other test words in the same group?), and %d "
      "analogies a : b :: c : d from %d pairs such as father : mother" % (len(members), len(groups), len(questions),
                                                                         len(pairs)))
print("%-16s %14s %10s" % ("", "same group", "analogies"))
for name, E in sets.items():
    U = E[[index[w] for w, _ in members]]
    U = U / np.linalg.norm(U, axis=1, keepdims=True)
    S = U @ U.T
    np.fill_diagonal(S, -np.inf)
    same = np.mean([members[j][1] == g for (_, g), j in zip(members, S.argmax(1))])
    right = np.mean([W.analogy(E, vocab, a, b, c) == d for a, b, c, d in questions])
    print("%-16s %14.3f %10.3f" % (name, same, right))

# 4. A map: the test words in two dimensions (the first two principal components of each set)
fig, axs = plt.subplots(1, 2, figsize=(9.6, 5.0))
labelled = {w for g, ws in groups.items() for w in ws[:4]}          # four words of each group are named
colours = dict(zip(groups, labplot.PALETTE[:6] + labplot.PALETTE[7:]))    # no yellow on white
for ax, name in zip(axs, ("SVD of PPMI", "SGNS")):
    X = sets[name][[index[w] for w, _ in members]]
    X = X / np.linalg.norm(X, axis=1, keepdims=True)
    X = X - X.mean(0)
    _, _, Vt = np.linalg.svd(X, full_matrices=False)
    Y = X @ Vt[:2].T
    for (w, g), (x, y) in zip(members, Y):
        ax.scatter(x, y, s=12, color=colours[g])
        if w in labelled:
            ax.annotate(w, (x, y), xytext=(2, 2), textcoords="offset points", fontsize=7, color=colours[g])
    ax.set_title(name)
    ax.set_xticks([])
    ax.set_yticks([])
for g, c in colours.items():
    axs[1].scatter([], [], color=c, label=g)
axs[1].legend(fontsize=7, loc="center left", bbox_to_anchor=(1.0, 0.5))
fig.suptitle("Words of seven groups, the vectors projected on two dimensions (four of each named)", fontweight="bold")
print(labplot.save(fig, "lab04_map"))

# 5. What the books say about men and women
jobs = [w for w in ("servant", "nurse", "cook", "maid", "governess", "doctor", "captain", "soldier", "sailor",
                    "farmer", "lawyer", "clergyman", "teacher", "master", "merchant", "officer", "artist", "poet")
        if w in index]
U = E_sg / np.linalg.norm(E_sg, axis=1, keepdims=True)
lean = sorted(((float(U[index[w]] @ U[index["she"]] - U[index[w]] @ U[index["he"]]), w) for w in jobs))
print("\ncos(job, she) - cos(job, he) in the SGNS vectors: %s" % ", ".join("%s %+.2f" % (w, s) for s, w in lean))
fig, ax = plt.subplots(figsize=(6.0, 4.4))
ax.barh([w for _, w in lean], [s for s, _ in lean], color=[labplot.PALETTE[3] if s > 0 else labplot.PALETTE[0]
                                                         for s, _ in lean])
ax.axvline(0, color="black", lw=0.8)
ax.set_xlabel("cos(word, she) - cos(word, he)")
ax.set_title("Jobs in the seventeen books: nearer she, or nearer he?")
ax.grid(axis="y", visible=False)
print(labplot.save(fig, "lab04_gender"))
