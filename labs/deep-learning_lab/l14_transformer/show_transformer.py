"""show_transformer.py (Lab 14): the sinusoidal positions; transformer encoders for NOVA 4 without positions, with
sinusoidal and with learnt positions, against the bag of embeddings and the LSTM; does the order of the
ingredients matter; the attention of the last layer; and the chosen model on the food test set, once."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402
import labplot  # noqa: E402
import optimsched  # noqa: E402
import text  # noqa: E402
import textnets  # noqa: E402
import train as T  # noqa: E402
import transformer as TR  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))

# 1. the positions
pe = TR.sinusoidal(200, 64)
fig, axs = plt.subplots(1, 2, figsize=(10.0, 3.6))
axs[0].imshow(pe.T, aspect="auto", cmap="RdBu_r", vmin=-1, vmax=1)
axs[0].set_xlabel("position t")
axs[0].set_ylabel("column of the code")
axs[0].set_title("sinusoidal positions, d = 64 (red +1, blue -1)", fontsize=9)
axs[0].grid(False)
for t0 in (20, 100):
    axs[1].plot(pe @ pe[t0] / (pe[t0] @ pe[t0]), label="position %d" % t0)
axs[1].set_xlabel("position t")
axs[1].set_ylabel("dot product with the code of one position (scaled)")
axs[1].set_title("near positions have similar codes", fontsize=9)
axs[1].legend(fontsize=8)
print(labplot.save(fig, "lab14_positions"))

# 2. the classifiers
vocab, sets = text.nova_sets()
# every model gets a fresh loader: the same shuffles, in the same order, for each
def train_loader():
    return text.loader(sets["train"], 64, shuffle=True, seed=0)


vl = text.loader(sets["val"], 256)
V = len(vocab)
n_batches = len(train_loader())
EPOCHS = 12
print("\nNOVA 4 from the ingredient list: %d lists to train, %d to validate, vocabulary %d; %d epochs each" % (
    len(sets["train"]), len(sets["val"]), V, EPOCHS))
makers = (("bag of embeddings", lambda: textnets.BagOfEmbeddings(V, 64), 3e-3),
          ("LSTM", lambda: textnets.SeqClassifier(V, 64, 64, "lstm"), 3e-3),
          ("transformer, no positions", lambda: TR.Encoder(V, 64, 4, 2, 128, 200, None), 1e-3),
          ("transformer, sinusoidal", lambda: TR.Encoder(V, 64, 4, 2, 128, 200, "sinusoidal"), 1e-3),
          ("transformer, learnt", lambda: TR.Encoder(V, 64, 4, 2, 128, 200, "learnt"), 1e-3))
runs = {}
for name, make, lr in makers:
    dl.seed(0)
    m = make().to(dev)
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=0.01)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: optimsched.warmup_cosine(s, n_batches, EPOCHS * n_batches))
    t0 = time.perf_counter()
    hist = T.fit(m, train_loader(), vl, opt, nn.BCEWithLogitsLoss(), dev, epochs=EPOCHS, clip=1.0, sched=sch, log=None)
    b = min(hist, key=lambda h: h["val_loss"])
    runs[name] = (m, hist, b)
    print("%-26s %7d parameters: best val loss %.4f at epoch %2d, val acc %.4f; %.1f s an epoch" % (
        name, dl.count_params(m), b["val_loss"], b["epoch"], b["val_acc"], (time.perf_counter() - t0) / EPOCHS))

fig, ax = plt.subplots(figsize=(6.4, 3.8))
for name, (m, hist, b) in runs.items():
    ax.plot([h["epoch"] for h in hist], [h["val_loss"] for h in hist], marker="o", ms=3, label=name)
ax.set_xlabel("epoch")
ax.set_ylabel("validation loss")
ax.set_title("NOVA 4 from the ingredient list")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab14_curves"))

# 3. does the order of the ingredients matter? the same validation lists, each shuffled
g = torch.Generator().manual_seed(0)
shuffled = [([ids[i] for i in torch.randperm(len(ids), generator=g).tolist()], y) for ids, y in sets["val"]]
print("\nvalidation accuracy with the tokens of every list in their order, and shuffled:")
for name, (m, hist, b) in runs.items():
    a1 = T.evaluate(m, vl, nn.BCEWithLogitsLoss(), dev)[1]
    a2 = T.evaluate(m, text.loader(shuffled, 256), nn.BCEWithLogitsLoss(), dev)[1]
    print("  %-26s %.4f  %.4f" % (name, a1, a2))

print("\nparameters by formula (n_params): this encoder %d; BERT-base sizes (30,522 tokens, d 768, 12 heads, "
      "12 blocks, hidden 3072, 512 learnt positions) %d" % (TR.n_params(V, 64, 4, 2, 128, 200, "sinusoidal"),
                                                            TR.n_params(30522, 768, 12, 12, 3072, 512, "learnt")))

# 4. the four heads of the last block on one validation list
m = runs["transformer, sinusoidal"][0].eval()
i = next(i for i, (ids, y) in enumerate(sets["val"]) if 12 <= len(ids) <= 16)
ids, y = sets["val"][i]
with torch.no_grad():
    m(torch.tensor([ids], device=dev), torch.tensor([len(ids)], device=dev))
W = m.blocks[-1].att.weights[0].cpu()
toks = [vocab.itos[t] for t in ids]
fig, axs = plt.subplots(1, 4, figsize=(12.0, 3.7))
for hh, a in enumerate(axs):
    a.imshow(W[hh], cmap="Blues", vmin=0, vmax=1)
    a.set_xticks(range(len(toks)))
    a.set_xticklabels(toks, rotation=90, fontsize=7)
    a.set_yticks(range(len(toks)))
    a.set_yticklabels(toks if hh == 0 else [], fontsize=7)
    a.set_title("block 2, head %d" % (hh + 1), fontsize=9)
    a.grid(False)
fig.suptitle("Self-attention in the last block of the encoder with sinusoidal positions", fontsize=10)
print(labplot.save(fig, "lab14_attention"))

# 5. the test set, once: the model with the lowest validation loss
best = min(runs, key=lambda n: runs[n][2]["val_loss"])
loss, acc = TR.test_once(runs[best][0], vocab, dev)
n_test = len(text.nova_test(vocab))
print("\nchosen on validation: %s" % best)
print("THE FOOD TEST SET, ONCE: %d lists: loss %.4f, accuracy %.4f" % (n_test, loss, acc))
