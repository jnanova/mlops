"""show_attention.py (Lab 13): what attention costs as lists grow; an attention classifier for NOVA 4 against the
bag of embeddings and the LSTM; what its pooling and its heads look at."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch import nn  # noqa: E402

import attention as A  # noqa: E402
import dl  # noqa: E402
import labplot  # noqa: E402
import text  # noqa: E402
import textnets  # noqa: E402
import train as T  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))

# 1. the cost of attention: T x T scores
print("\nself-attention of 4 sequences x 4 heads, 32 numbers a head: time and the size of the weights")
Ts, mine, fused = [64, 128, 256, 512, 1024, 2048], [], []
for Tn in Ts:
    q = torch.randn(4, 4, Tn, 32, device=dev)
    reps = 5
    for f, store in ((lambda: A.attention(q, q, q), mine), (lambda: F.scaled_dot_product_attention(q, q, q), fused)):
        f()
        with dl.Timer(dev) as t:
            for _ in range(reps):
                f()
        store.append(t.seconds / reps * 1e3)
    print("  T = %5d: by hand %8.2f ms, F.scaled_dot_product_attention %8.2f ms; weights %7.1f MB in float32" % (
        Tn, mine[-1], fused[-1], 4 * 4 * Tn * Tn * 4 / 1e6))
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.loglog(Ts, mine, marker="o", label="by hand (the T x T weights are stored)")
ax.loglog(Ts, fused, marker="s", label="F.scaled_dot_product_attention")
ax.loglog(Ts, [mine[0] * (n / Ts[0]) ** 2 for n in Ts], ls="--", color="grey", label="grows as T squared")
ax.set_xlabel("sequence length T")
ax.set_ylabel("milliseconds per call")
ax.set_title("The cost of attention (%s)" % ("GPU" if dev.type == "cuda" else "CPU, 4 threads"))
ax.legend(fontsize=8)
print(labplot.save(fig, "lab13_cost"))

# 2. NOVA 4 from the list, with attention
vocab, sets = text.nova_sets()
# every model gets a fresh loader: the same shuffles, in the same order, for each
def train_loader():
    return text.loader(sets["train"], 64, shuffle=True, seed=0)


vl = text.loader(sets["val"], 256)
print("\nNOVA 4 from the ingredient list: %d lists to train, %d to validate" % (len(sets["train"]), len(sets["val"])))
results = {}
for name, make in (("bag of embeddings", lambda: textnets.BagOfEmbeddings(len(vocab), 64)),
                   ("LSTM", lambda: textnets.SeqClassifier(len(vocab), 64, 64, "lstm")),
                   ("attention", lambda: A.AttnClassifier(len(vocab), 64, 4))):
    dl.seed(0)
    m = make().to(dev)
    opt = torch.optim.AdamW(m.parameters(), lr=3e-3, weight_decay=0.01)
    t0 = time.perf_counter()
    hist = T.fit(m, train_loader(), vl, opt, nn.BCEWithLogitsLoss(), dev, epochs=12, clip=1.0, log=None)
    b = min(hist, key=lambda h: h["val_loss"])
    results[name] = m
    print("%-18s %7d parameters: best val loss %.4f at epoch %2d, val acc %.4f; %.1f s an epoch" % (
        name, dl.count_params(m), b["val_loss"], b["epoch"], b["val_acc"], (time.perf_counter() - t0) / 12))
att = results["attention"]

print("\nthe tokens that most often get the largest pooling weight (validation lists):")
for tok, c in A.top_tokens(att, vocab, sets["val"], dev, k=12):
    print("  %-12s %4d" % (tok, c))

# 3. the pooling weights on four validation lists, as coloured words
att.eval()
picks = [i for i, (ids, y) in enumerate(sets["val"]) if 12 <= len(ids) <= 30][:4]
cmap = plt.get_cmap("Oranges")
fig, axs = plt.subplots(len(picks), 1, figsize=(9.0, 1.15 * len(picks)))
for a, i in zip(axs, picks):
    ids, y = sets["val"][i]
    with torch.no_grad():
        z = att(torch.tensor([ids], device=dev), torch.tensor([len(ids)], device=dev))
    w = att.pool_weights[0].cpu()
    w = w / w.max()
    xpos, ypos = 0.0, 0.75
    for tid, wt in zip(ids, w.tolist()):
        tok = vocab.itos[tid]
        if xpos > 0.93:
            xpos, ypos = 0.0, ypos - 0.42
        a.text(xpos, ypos, tok, fontsize=8, family="monospace", va="center",
               bbox=dict(boxstyle="square,pad=0.15", fc=cmap(0.85 * wt), ec="none"))
        xpos += 0.0085 * (len(tok) + 1) + 0.004
    a.set_title("NOVA 4: %s; the model's probability %.2f" % ("yes" if y else "no", torch.sigmoid(z).item()),
                fontsize=8, loc="left")
    a.set_xlim(0, 1)
    a.set_ylim(-0.2, 1)
    a.axis("off")
fig.suptitle("Where the learnt query looks: darker = a larger pooling weight", fontsize=10)
print(labplot.save(fig, "lab13_pool_weights"))

# 4. the four heads of the self-attention layer on one short list
i = next(i for i, (ids, y) in enumerate(sets["val"]) if 10 <= len(ids) <= 14)
ids, y = sets["val"][i]
with torch.no_grad():
    att(torch.tensor([ids], device=dev), torch.tensor([len(ids)], device=dev))
W = att.att.weights[0].cpu()
toks = [vocab.itos[t] for t in ids]
fig, axs = plt.subplots(1, 4, figsize=(12.0, 3.6))
for hh, a in enumerate(axs):
    a.imshow(W[hh], cmap="Blues", vmin=0, vmax=1)
    a.set_xticks(range(len(toks)))
    a.set_xticklabels(toks, rotation=90, fontsize=7)
    a.set_yticks(range(len(toks)))
    a.set_yticklabels(toks if hh == 0 else [], fontsize=7)
    a.set_title("head %d" % (hh + 1), fontsize=9)
    a.grid(False)
fig.suptitle("Self-attention weights (row: the token that looks; column: the token it looks at)", fontsize=10)
print(labplot.save(fig, "lab13_heads"))
