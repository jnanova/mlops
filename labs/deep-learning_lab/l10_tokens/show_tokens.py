"""show_tokens.py (Lab 10): the ingredient lists as characters, words and byte-pair subwords; a bag of embeddings
for NOVA 4 against a bag of words; and the nearest neighbours of a few tokens in the learnt embedding."""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402

import dl  # noqa: E402
import labplot  # noqa: E402
import tokens as K  # noqa: E402
import train as T  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
df = dl.food()
df = df[df["ingredients"].notna() & df["nova_group"].notna()]
tr, va = dl.food_split(df, "train"), dl.food_split(df, "val")
print("lists with a NOVA group: %d to train (NOVA 4: %.3f), %d to validate (NOVA 4: %.3f)" % (
    len(tr), (tr["nova_group"] == 4).mean(), len(va), (va["nova_group"] == 4).mean()))
ex = tr["ingredients"].iloc[7]
print("\nan example: %r" % ex)
print("as words:   %s" % K.words(ex))

tok_tr = [K.words(t) for t in tr["ingredients"]]
tok_va = [K.words(t) for t in va["ingredients"]]
wc = collections.Counter(w for toks in tok_tr for w in toks if w.isalpha())
merges = K.bpe_train(wc, 500)
print("as BPE:     %s" % [s for w in K.words(ex) for s in (K.bpe_encode(w, merges) if w.isalpha() else [w])])
print("the first 12 merges: %s" % ", ".join("%s+%s" % m for m in merges[:12]))
chars = sorted(set("".join(tr["ingredients"])))
vocab = K.Vocab.build(tok_tr, min_count=3)
unk_va = sum(t not in vocab.stoi for toks in tok_va for t in toks) / sum(len(t) for t in tok_va)
n_char = [len(t) for t in tr["ingredients"]]
n_word = [len(t) for t in tok_tr]
n_bpe = [sum(len(K.bpe_encode(w, merges)) if w.isalpha() else 1 for w in toks) for toks in tok_tr]
print("\n%-28s %10s %12s" % ("tokens", "vocabulary", "median length"))
print("%-28s %10d %12d" % ("characters", len(chars), sorted(n_char)[len(n_char) // 2]))
print("%-28s %10d %12d" % ("words (seen 3 times or more)", len(vocab), sorted(n_word)[len(n_word) // 2]))
print("%-28s %10d %12d" % ("BPE, 500 merges", len({s for w in wc for s in K.bpe_encode(w, merges)}) + len(chars),
                           sorted(n_bpe)[len(n_bpe) // 2]))
print("share of validation tokens that are <unk> in the word vocabulary: %.4f" % unk_va)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for name, n in (("characters", n_char), ("BPE subwords", n_bpe), ("words", n_word)):
    ax.hist(n, bins=60, range=(0, 600), histtype="step", lw=1.6, label=name)
ax.set_xlabel("length of a list, in tokens")
ax.set_ylabel("lists")
ax.set_title("The same %d lists cut three ways" % len(tr))
ax.legend()
print(labplot.save(fig, "lab10_lengths"))


def items(tok_lists, labels, max_len=200):
    return [(vocab.encode(t)[:max_len] or [1], float(g == 4)) for t, g in zip(tok_lists, labels)]


def collate(batch):
    ids, lengths = K.pad_batch([b[0] for b in batch])
    return ids, lengths, torch.tensor([b[1] for b in batch])


tr_items, va_items = items(tok_tr, tr["nova_group"]), items(tok_va, va["nova_group"])
tl = DataLoader(tr_items, batch_size=64, shuffle=True, collate_fn=collate, generator=torch.Generator().manual_seed(0))
vl = DataLoader(va_items, batch_size=256, collate_fn=collate)
lossf = nn.BCEWithLogitsLoss()

dl.seed(0)
model = K.BagOfEmbeddings(len(vocab), 64).to(dev)
opt = torch.optim.AdamW(model.parameters(), lr=3e-3, weight_decay=0.01)
print("\nbag of embeddings: %d tokens x 64 = %d parameters; AdamW lr 3e-3; 15 epochs" % (len(vocab),
                                                                                       dl.count_params(model)))
hist = T.fit(model, tl, vl, opt, lossf, dev, epochs=15, log=None)
b = min(hist, key=lambda h: h["val_loss"])
print("best val loss %.4f at epoch %d: val acc %.4f" % (b["val_loss"], b["epoch"], b["val_acc"]))


class BagOfWords(nn.Module):
    """Logistic regression on which words a list contains (0 or 1 for each word of the vocabulary)."""

    def __init__(self, V):
        super().__init__()
        self.V = V
        self.lin = nn.Linear(V, 1)

    def forward(self, ids, lengths):
        x = torch.zeros(len(ids), self.V, device=ids.device).scatter_(1, ids, 1.0)
        x[:, 0] = 0
        return self.lin(x).reshape(-1)


dl.seed(0)
bow = BagOfWords(len(vocab)).to(dev)
opt = torch.optim.AdamW(bow.parameters(), lr=3e-3, weight_decay=0.01)
hb = T.fit(bow, tl, vl, opt, lossf, dev, epochs=15, log=None)
bb = min(hb, key=lambda h: h["val_loss"])
print("bag of words (logistic regression, %d parameters): best val loss %.4f at epoch %d: val acc %.4f" % (
    dl.count_params(bow), bb["val_loss"], bb["epoch"], bb["val_acc"]))
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot([h["epoch"] for h in hist], [h["val_acc"] for h in hist], marker="o", label="bag of embeddings")
ax.plot([h["epoch"] for h in hb], [h["val_acc"] for h in hb], marker="s", label="bag of words")
ax.set_xlabel("epoch")
ax.set_ylabel("validation accuracy")
ax.set_title("NOVA 4 from the ingredient list")
ax.legend()
print(labplot.save(fig, "lab10_nova"))

print("\nnearest tokens in the learnt embedding (cosine similarity)")
for w in ("sugar", "maltodextrin", "milk", "flavour", "salt", "emulsifier"):
    if w in vocab.stoi:
        print("  %-13s %s" % (w, ", ".join("%s %.2f" % p for p in K.nearest(model.emb.weight, vocab, w, 5))))

# the embeddings of the 300 most frequent tokens, on their first two principal components, coloured by how hard
# each token pushes the logit towards NOVA 4 (its embedding times the weights of the output layer)
with torch.no_grad():
    E = model.emb.weight[2:302].detach().cpu()                 # ids 2.. are the tokens by frequency
    push = (E @ model.out.weight.detach().cpu().reshape(-1)).numpy()
    Ec = E - E.mean(0)
    _, _, V = torch.linalg.svd(Ec, full_matrices=False)
    P = (Ec @ V[:2].T).numpy()
fig, ax = plt.subplots(figsize=(7.0, 5.0))
lim = max(abs(push.min()), abs(push.max()))
sc = ax.scatter(P[:, 0], P[:, 1], c=push, cmap="coolwarm", vmin=-lim, vmax=lim, s=14)
show = ["sugar", "salt", "milk", "water", "maltodextrin", "emulsifier", "flavour", "flavouring", "colour", "wheat",
        "rice", "dal", "oil", "palm", "ins", "starch", "dextrose", "spices", "cocoa", "preservative", "acidity",
        "vegetable", "chilli", "turmeric", "powder", "glucose", "stabilizer", "lentil", "gram", "seeds"]
for w in show:
    i = vocab.stoi.get(w)
    if i is not None and 2 <= i < 302:
        ax.annotate(w, P[i - 2], fontsize=7, xytext=(3, 2), textcoords="offset points")
fig.colorbar(sc, ax=ax, label="push towards NOVA 4 (embedding . output weights)")
ax.set_xlabel("principal component 1")
ax.set_ylabel("principal component 2")
ax.set_title("Embeddings of the 300 most frequent tokens")
print(labplot.save(fig, "lab10_embeddings"))
