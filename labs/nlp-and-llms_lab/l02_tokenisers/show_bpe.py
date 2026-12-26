"""show_bpe.py (Lab 2): GPT-2's tokeniser rebuilt and checked against the library; a byte-level BPE learnt from the
ingredient lists, and what more merges buy; the token tax: the same Declaration in eleven languages through six
tokenisers; WordPiece checked against mBERT and MuRIL."""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import bpe as B  # noqa: E402
import labplot  # noqa: E402
import nlp  # noqa: E402

labplot.setup()
food = nlp.food()
train, val = nlp.food_split(food, "train"), nlp.food_split(food, "val")

# 1. GPT-2's tokeniser, rebuilt
gpt2 = nlp.tokenizer("gpt2")
vocab, ranks = B.tables("gpt2")
line = "Ingredients: wheat flour (maida), sugar, edible vegetable oil (palmolein), salt, E500(ii)."
pieces = B.pretokenize(line)
print("pieces:  %s" % pieces)
toks = [s for p in pieces for s in B.merge_word(B.to_symbols(p), ranks)]
print("tokens:  %s" % toks)
print("ids:     %s" % B.encode(line, vocab, ranks))
texts = (food["product_name"].tolist() + train["ingredients"].dropna().tolist()[:2000]
         + list(nlp.udhr().values()))
with nlp.Timer() as t1:
    mine = [B.encode(x, vocab, ranks) for x in texts]
with nlp.Timer() as t2:
    lib = [e.ids for e in gpt2.encode_batch(texts)]
same = sum(a == b for a, b in zip(mine, lib))
print("\n%d texts (%d characters): the same ids as the tokenizers library for %d of them" % (
    len(texts), sum(len(x) for x in texts), same))
print("time: %.2f s in Python, %.3f s in the library (written in Rust)" % (t1.seconds, t2.seconds))
back = sum(B.decode(ids, vocab) == x for ids, x in zip(lib, texts))
print("decode gives the text back for %d of %d" % (back, len(texts)))

# 2. A byte-level BPE learnt from the ingredient lists
pieces = collections.Counter(p for x in train["ingredients"].dropna() for p in B.pretokenize(x))
with nlp.Timer() as t:
    merges = B.train_bpe(pieces, 1000)
print("\n1000 merges learnt from %d different pieces of the training lists in %.1f s" % (len(pieces), t.seconds))
print("the first 16: %s" % ", ".join("%s+%s" % m for m in merges[:16]))
print("merges 990 to 999: %s" % ", ".join("%s+%s" % m for m in merges[990:1000]))
emma = nlp.books()["austen-emma.txt"]
emma = emma[emma.index("CHAPTER I"):][:200000]
val_text = "\n".join(val["ingredients"].dropna())


def bytes_per_token(text, ranks):
    n = sum(len(B.merge_word(B.to_symbols(p), ranks)) for p in B.pretokenize(text))
    return len(text.encode("utf-8")) / n


steps = [0, 50, 100, 200, 400, 700, 1000]
curve = {"ingredient lists (validation)": [], "Emma (a novel)": []}
for k in steps:
    rk = {m: r for r, m in enumerate(merges[:k])}
    curve["ingredient lists (validation)"].append(bytes_per_token(val_text, rk))
    curve["Emma (a novel)"].append(bytes_per_token(emma, rk))
print("\nbytes per token  %s" % " ".join("%7d" % k for k in steps))
for name, v in curve.items():
    print("%-31s %s" % (name, " ".join("%7.2f" % x for x in v)))
g_food = len(val_text.encode()) / len(gpt2.encode(val_text).ids)
g_emma = len(emma.encode()) / len(gpt2.encode(emma).ids)
print("GPT-2 (50,000 merges, learnt from web text): lists %.2f, Emma %.2f bytes per token" % (g_food, g_emma))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for (name, v), c in zip(curve.items(), labplot.PALETTE):
    ax.plot(steps, v, marker="o", color=c, label="our BPE on " + name)
ax.axhline(g_food, ls="--", color=labplot.PALETTE[0], lw=1, label="GPT-2 on the lists")
ax.axhline(g_emma, ls="--", color=labplot.PALETTE[1], lw=1, label="GPT-2 on Emma")
ax.set_xlabel("merges learnt from the training lists")
ax.set_ylabel("bytes per token")
ax.set_title("More merges, longer tokens: most of all in the text they came from")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab02_compression"))

# 3. The token tax
names = ["gpt2", "smollm2", "qwen3", "mbert", "muril", "foodgpt"]
labels = {"gpt2": "GPT-2", "smollm2": "SmolLM2", "qwen3": "Qwen3", "mbert": "mBERT", "muril": "MuRIL",
          "foodgpt": "foodgpt (ours)"}
toks = {n: nlp.tokenizer(n) for n in names}
udhr = nlp.udhr()
langs = list(udhr)
count = {n: {c: len(toks[n].encode(udhr[c], add_special_tokens=False).ids) for c in langs} for n in names}
tax = np.array([[count[n][c] / count[n]["eng"] for c in langs] for n in names])
print("\ntokens for the Declaration, as a multiple of English (the vocabulary size in brackets)")
print("%-22s %s" % ("", " ".join("%6s" % c for c in langs)))
for n, row in zip(names, tax):
    print("%-22s %s" % ("%s (%d)" % (labels[n], toks[n].get_vocab_size()), " ".join("%6.2f" % x for x in row)))
fig, ax = plt.subplots(figsize=(7.4, 3.6))
im = ax.imshow(tax, cmap="Oranges", vmin=0, vmax=min(tax.max(), 15), aspect="auto")
ax.set_xticks(range(len(langs)))
ax.set_xticklabels([nlp.LANGUAGES[c] for c in langs], rotation=40, ha="right")
ax.set_yticks(range(len(names)))
ax.set_yticklabels([labels[n] for n in names])
for i in range(len(names)):
    for j in range(len(langs)):
        ax.text(j, i, "%.1f" % tax[i, j], ha="center", va="center", fontsize=7,
                color="white" if tax[i, j] > 0.6 * min(tax.max(), 15) else "black")
ax.grid(False)
ax.set_title("The token tax: tokens for the same text, English = 1")
fig.colorbar(im, ax=ax, shrink=0.8)
print(labplot.save(fig, "lab02_token_tax"))


# 4. Fertility: tokens per word in three treebanks
def words_of(name, n=3000):
    out = []
    for ln in nlp.open_text(nlp.conllu_path(name)).splitlines():
        f = ln.split("\t")
        if len(f) == 10 and f[0].isdigit() and f[3] != "PUNCT":
            out.append(f[1])
    return out[:n]


sets = {"English (EWT)": words_of("en_ewt-ud-dev.conllu.gz"), "Hindi (PUD)": words_of("hi_pud-ud-test.conllu.gz"),
        "Telugu (MTG)": words_of("te_mtg-ud-test.conllu.gz")}
print("\nfertility: tokens per word (the first 3,000 words of each treebank, punctuation left out)")
print("%-16s %s" % ("", " ".join("%14s" % s for s in sets)))
for n in names:
    print("%-16s %s" % (labels[n], " ".join("%14.2f" % B.fertility(toks[n], w) for w in sets.values())))

# 5. WordPiece, checked against two libraries' tokenisers
for n in ("mbert", "muril"):
    t = toks[n]
    words = sorted({w for c in ("eng", "hin", "tam", "urd")
                    for w, _ in t.pre_tokenizer.pre_tokenize_str(t.normalizer.normalize_str(udhr[c]))})
    v = t.get_vocab()
    agree = sum(B.wordpiece(w, v) == t.encode(w, add_special_tokens=False).tokens for w in words)
    print("%s: our WordPiece gives the library's pieces for %d of %d words of four Declarations" % (
        labels[n], agree, len(words)))
w = "\u0938\u094d\u0935\u0924\u0902\u0924\u094d\u0930\u0924\u093e"
print("the Hindi word for freedom: mBERT %s; MuRIL %s" % (B.wordpiece(w, toks["mbert"].get_vocab()),
                                                       B.wordpiece(w, toks["muril"].get_vocab())))
