"""show_text.py (Lab 1): the Universal Declaration of Human Rights in eleven languages as bytes, code points and
aksharas; the words that Unicode normalisation changes; sentences and tokens of a novel; Zipf's and Heaps' laws in
the 18 books; and a spelling corrector for ingredient lists, measured on made-up typing slips."""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labplot  # noqa: E402
import nlp  # noqa: E402
import text as T  # noqa: E402

labplot.setup()

# 1. The same Declaration in eleven languages, and Telugu sentences of the Telugu treebank
texts = dict(nlp.udhr())
te = nlp.open_text(nlp.conllu_path("te_mtg-ud-train.conllu.gz"))
texts["tel"] = "\n".join(line[len("# text = "):] for line in te.splitlines() if line.startswith("# text = "))
names = dict(nlp.LANGUAGES, tel="Telugu")
print("%-10s %8s %8s %9s %12s %12s %14s" % ("language", "bytes", "chars", "aksharas", "bytes/char",
                                            "chars/akshara", "bytes vs eng"))
rows = []
for code, t in texts.items():
    words = t.split()
    n_bytes = sum(sum(T.utf8_lengths(w)) for w in words)
    n_chars = sum(len(w) for w in words)
    n_ak = sum(len(T.aksharas(w)) for w in words)
    rel = n_bytes / sum(len(w.encode("utf-8")) for w in texts["eng"].split()) if code != "tel" else float("nan")
    rows.append((names[code], n_bytes, n_chars, n_ak, n_bytes / n_chars, n_chars / n_ak, rel))
    print("%-10s %8d %8d %9d %12.2f %12.2f %14s" % (names[code], n_bytes, n_chars, n_ak, n_bytes / n_chars,
                                                   n_chars / n_ak, "-" if code == "tel" else "%.2f" % rel))
print("(the words of each text, without the spaces between them; Telugu is a different text, so it has no ratio)")
word = "\u0c38\u0c4d\u0c35\u0c3e\u0c24\u0c02\u0c24\u0c4d\u0c30\u0c4d\u0c2f\u0c02"     # Telugu: svaatantryam, freedom
print("\nthe Telugu word %s: %d code points, %d bytes, aksharas %s" % (word, len(word), sum(T.utf8_lengths(word)),
                                                                     T.aksharas(word)))
for c, u, name, cat in T.codepoints(word):
    print("    %s  %-7s %-3s %s" % (c, u, cat, name))

fig, ax = plt.subplots(figsize=(6.6, 3.6))
order = sorted(rows, key=lambda r: r[1] / r[3])
ax.barh([r[0] for r in order], [r[1] / r[3] for r in order], color=labplot.PALETTE[0])
for i, r in enumerate(order):
    ax.text(r[1] / r[3] + 0.08, i, "%.1f" % (r[1] / r[3]), va="center", fontsize=8)
ax.set_xlabel("UTF-8 bytes per akshara (grapheme cluster)")
ax.set_title("What a reader sees as one unit costs 1 to 7 bytes on average")
ax.grid(axis="y", visible=False)
print(labplot.save(fig, "lab01_bytes"))

# 2. Normalisation: the words that NFC and NFKC change
print("\nwords that normalisation changes (each word of the Declaration, in the form in the file)")
for code in ("hin", "pan", "ben", "eng"):
    words = texts[code].split()
    nfc = collections.Counter(w for w in words if T.normalise(w, "NFC") != w)
    nfkc = collections.Counter(w for w in words if T.normalise(w, "NFKC") != w)
    ex = nfc.most_common(1)[0][0] if nfc else ""
    print("%-8s NFC changes %3d words, NFKC %3d%s" % (names[code], sum(nfc.values()), sum(nfkc.values()),
                                                     ("; for example %s: %s -> %s" % (
                                                         ex, " ".join(u for _, u, _, _ in T.codepoints(ex)),
                                                         " ".join(u for _, u, _, _ in T.codepoints(
                                                             T.normalise(ex, "NFC"))))) if ex else ""))
print("a search for a word typed with the other code points finds nothing unless both sides are normalised")

# 3. Sentences and tokens of a novel
emma = nlp.books()["austen-emma.txt"]
body = emma[emma.index("CHAPTER I"):]
paras = [" ".join(p.split()) for p in body.split("\n\n") if p.strip() and not p.strip().startswith("CHAPTER")]
with nlp.Timer() as t:
    sents = [s for p in paras for s in T.sentences(p)]
    toks = [T.tokenize(s) for s in sents]
lengths = [len(x) for x in toks]
print("\nEmma: %d paragraphs, %d sentences, %d tokens in %.2f s; tokens per sentence: median %d, longest %d"
      % (len(paras), len(sents), sum(lengths), t.seconds, int(np.median(lengths)), max(lengths)))
for s in sents[3:6]:
    print("    ", s[:110] + ("..." if len(s) > 110 else ""))

# 4. Zipf and Heaps
words = nlp.book_words()
counts = collections.Counter(words)
slope = T.zipf_slope(counts)
print("\nthe 18 books: %d words, %d different; Zipf slope (ranks 10 to 10,000) %.3f" % (len(words), len(counts), slope))
print("the 10 most frequent: %s" % ", ".join("%s %d" % wc for wc in counts.most_common(10)))
once = sum(1 for c in counts.values() if c == 1)
print("words seen once (hapax legomena): %d, %.1f%% of the vocabulary" % (once, 100 * once / len(counts)))
f = np.array(sorted(counts.values(), reverse=True))
r = np.arange(1, len(f) + 1)
fig, ax = plt.subplots(figsize=(6.0, 4.0))
ax.loglog(r, f, lw=1.6, label="the 18 books")
sel = slice(9, min(10000, len(f)))
b0 = np.mean(np.log10(f[sel])) - slope * np.mean(np.log10(r[sel]))      # the intercept of the same least squares line
ax.loglog(r, 10 ** b0 * r ** slope, ls="--", color=labplot.PALETTE[3], label="slope %.2f (fit, ranks 10 to 10,000)"
          % slope)
for w in ("the", "food", "sugar"):
    if w in counts:
        k = list(dict(counts.most_common()).keys()).index(w) + 1
        ax.plot([k], [counts[w]], "o", ms=4, color=labplot.PALETTE[7])
        ax.annotate(w, (k, counts[w]), xytext=(6, 6), textcoords="offset points", fontsize=8)
ax.set_xlabel("rank of the word")
ax.set_ylabel("frequency")
ax.set_title("Zipf's law: frequency falls as a power of rank")
ax.legend()
print(labplot.save(fig, "lab01_zipf"))

moby = nlp.book_words(["melville-moby_dick.txt"])
K, beta = T.heaps_fit(moby)
grow, seen = [], set()
for i, w in enumerate(moby, 1):
    seen.add(w)
    if i % 500 == 0:
        grow.append((i, len(seen)))
n = np.array([g[0] for g in grow])
v = np.array([g[1] for g in grow])
print("\nMoby Dick: %d words, %d different; Heaps fit V(n) = %.1f n^%.3f" % (len(moby), len(seen), K, beta))
fig, ax = plt.subplots(figsize=(6.0, 3.8))
ax.plot(n, v, lw=1.8, label="Moby Dick")
ax.plot(n, K * n ** beta, ls="--", color=labplot.PALETTE[3], label="V(n) = %.1f n^%.2f" % (K, beta))
ax.set_xlabel("n (words read)")
ax.set_ylabel("V(n) (different words)")
ax.set_title("Heaps' law: new words keep coming, ever more slowly")
ax.legend()
print(labplot.save(fig, "lab01_heaps"))

# 5. A spelling corrector for ingredient lists
food = nlp.food()
train = nlp.food_split(food, "train")
known = collections.Counter(w for t in train["ingredients"].dropna() for w in T.tokenize(t.lower()) if w.isalpha())
print("\ningredient words of the training products: %d tokens, %d different" % (sum(known.values()), len(known)))
rng = random.Random(1)
letters = "abcdefghijklmnopqrstuvwxyz"
pool = sorted(w for w, c in known.items() if c >= 20 and len(w) >= 4)


def slip(w, kind):
    i = rng.randrange(len(w))
    if kind == "delete":
        return w[:i] + w[i + 1:]
    if kind == "insert":
        return w[:i] + rng.choice(letters) + w[i:]
    if kind == "substitute":
        return w[:i] + rng.choice(letters.replace(w[i], "")) + w[i + 1:]
    i = rng.randrange(len(w) - 1)
    return w[:i] + w[i + 1] + w[i] + w[i + 2:]


print("made-up slips in 200 frequent words of each kind (a slip that makes another known word is skipped)")
print("%-12s %8s %8s %8s" % ("slip", "fixed", "wrong", "kept"))
results = {}
with nlp.Timer() as t:
    for kind in ("delete", "insert", "substitute", "transpose"):
        fixed = wrong = kept = 0
        tried = 0
        while tried < 200:
            w = rng.choice(pool)
            s = slip(w, kind)
            if s in known or s == w:
                continue
            tried += 1
            c = T.correct(s, known)
            fixed += c == w
            kept += c == s
            wrong += c not in (w, s)
        results[kind] = (fixed, wrong, kept)
        print("%-12s %8d %8d %8d" % (kind, fixed, wrong, kept))
print("800 corrections in %.1f s" % t.seconds)
val = nlp.food_split(food, "val")
unseen = collections.Counter(w for x in val["ingredients"].dropna() for w in T.tokenize(x.lower())
                             if w.isalpha() and len(w) >= 5 and w not in known)
print("\nwords of the validation lists never seen in training, and what the corrector makes of them:")
for w, _ in unseen.most_common(12):
    print("    %-16s -> %s" % (w, T.correct(w, known)))
