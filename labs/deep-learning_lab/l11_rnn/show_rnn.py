"""show_rnn.py (Lab 11): the unrolled loop against nn.RNN; how far back the gradient reaches in a plain RNN and in
an LSTM; and recurrent classifiers of the ingredient lists against the bag of embeddings."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402
import labplot  # noqa: E402
import rnn as R  # noqa: E402
import text  # noqa: E402
import textnets  # noqa: E402
import train as T  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
torch.manual_seed(0)
net = nn.RNN(16, 32, batch_first=True)
x = torch.randn(4, 50, 16)
out, h = R.rnn_forward(x, torch.zeros(4, 32), net)
ref, _ = net(x)
print("50 steps of a plain RNN by hand against nn.RNN: largest difference %.1e" % float((out - ref).abs().max().detach()))

T_ = 60
fig, ax = plt.subplots(figsize=(6.8, 4.0))
print("\n|dL/dh_t| for the loss at step %d, at t = 59, 49, 39, 19 and 0 (32 units)" % (T_ - 1))
curves = [("RNN, W_hh x %g" % s, R.grad_norms_through_time(T_, s, 0)) for s in (0.5, 1.0, 2.0, 3.0)]
curves.append(("LSTM", R.grad_norms_through_time(T_, 1.0, 0, kind="lstm")))
# an LSTM whose forget gates start open: bias of the f block + 3 (the f block is the second quarter)
torch.manual_seed(0)
cell = nn.LSTMCell(32, 32)
with torch.no_grad():
    cell.bias_ih[32:64] += 3.0
xs = torch.randn(T_, 1, 32)
hh, cc, hs = torch.zeros(1, 32), torch.zeros(1, 32), []
for t in range(T_):
    hh, cc = R.lstm_step(xs[t], hh, cc, cell.weight_ih, cell.weight_hh, cell.bias_ih, cell.bias_hh)
    hh.retain_grad()
    hs.append(hh)
hs[-1].sum().backward()
curves.append(("LSTM, forget bias + 3", [float(v.grad.norm()) for v in hs]))
for i, (name, g) in enumerate(curves):
    back = [T_ - 1 - t for t in range(T_)]
    ax.plot(back, [max(v, 1e-30) for v in g], label=name, color=labplot.PALETTE[i % 8])
    print("  %-24s " % name + " ".join("%9.2e" % g[t] for t in (T_ - 1, T_ - 11, T_ - 21, T_ - 41, 0)))
ax.set_yscale("log")
ax.set_ylim(1e-20, 1e8)
ax.set_xlabel("steps back from the loss")
ax.set_ylabel("norm of dL/dh_t")
ax.set_title("How far back the gradient reaches")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab11_grad_through_time"))

vocab, sets = text.nova_sets()
# every model gets a fresh loader: the same shuffles, in the same order, for each
def train_loader():
    return text.loader(sets["train"], 64, shuffle=True, seed=0)


vl = text.loader(sets["val"], 256)
print("\nNOVA 4 from the ingredient list: %d lists to train, %d to validate, vocabulary %d" % (
    len(sets["train"]), len(sets["val"]), len(vocab)))
runs = {}
for name, make in (("bag of embeddings", lambda: textnets.BagOfEmbeddings(len(vocab), 64)),
                   ("RNN", lambda: R.SeqClassifier(len(vocab), 64, 64, "rnn")),
                   ("GRU", lambda: R.SeqClassifier(len(vocab), 64, 64, "gru")),
                   ("LSTM", lambda: R.SeqClassifier(len(vocab), 64, 64, "lstm"))):
    dl.seed(0)
    m = make().to(dev)
    opt = torch.optim.AdamW(m.parameters(), lr=3e-3, weight_decay=0.01)
    t0 = time.perf_counter()
    hist = T.fit(m, train_loader(), vl, opt, nn.BCEWithLogitsLoss(), dev, epochs=12, clip=1.0, log=None)
    secs = time.perf_counter() - t0
    b = min(hist, key=lambda h: h["val_loss"])
    runs[name] = hist
    print("%-18s %7d parameters: best val loss %.4f at epoch %2d, val acc %.4f; %.1f s an epoch" % (
        name, dl.count_params(m), b["val_loss"], b["epoch"], b["val_acc"], secs / 12))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for name, hist in runs.items():
    ax.plot([h["epoch"] for h in hist], [h["val_loss"] for h in hist], marker="o", label=name)
ax.set_xlabel("epoch")
ax.set_ylabel("validation loss")
ax.set_title("NOVA 4 from the ingredient list")
ax.legend()
print(labplot.save(fig, "lab11_classifiers"))
