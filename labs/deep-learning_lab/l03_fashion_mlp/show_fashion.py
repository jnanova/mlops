"""show_fashion.py (Lab 3): the images; one batch learnt by heart (also with labels drawn at random); perceptrons of
the same size but different depths; the speed of training against the batch size; and the mistakes of the best
network on the validation images."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402
import fashion as F  # noqa: E402
import images  # noqa: E402
import labplot  # noqa: E402
import train as T  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
xt, yt = dl.fashion("train")
print("training images %s %s, labels %s; validation %d; test %d (locked until Lab 8)" % (
    tuple(xt.shape), xt.dtype, tuple(yt.shape), len(dl.fashion("val")[1]), len(dl.fashion("test")[1])))
mean, sd = F.pixel_stats(xt)
print("pixels of the training images: mean %.4f, sd %.4f (on the scale 0 to 1)" % (mean, sd))
print("images per class:", torch.bincount(yt).tolist())

fig, ax = plt.subplots(figsize=(9.0, 5.0))
idx = torch.cat([torch.nonzero(yt == c).flatten()[:8] for c in range(10)])
images.show_grid(ax, xt[idx].reshape(10, 8, 28, 28).transpose(0, 1).reshape(80, 28, 28), n_cols=10)
ax.set_title("Eight training images of each class: " + ", ".join(dl.FASHION_CLASSES), fontsize=8)
print(labplot.save(fig, "lab03_samples"))

tr, va = F.make_loaders(batch=128, seed=0)
xb, yb = next(iter(tr))
xb, yb = xb[:64].to(dev), yb[:64].to(dev)
curves = {}
for name, labels, lr in (("true labels, lr 1e-3", yb, 1e-3), ("random labels, lr 1e-3", None, 1e-3),
                         ("true labels, lr 1.0", yb, 1.0)):
    dl.seed(0)
    if labels is None:
        labels = torch.randint(0, 10, (64,), generator=torch.Generator().manual_seed(1)).to(dev)
    curves[name] = F.overfit_one_batch(F.mlp(2, 256).to(dev), xb, labels, steps=300, lr=lr)
    c = curves[name]
    print("one batch of 64, %-23s loss after 1, 50, 300 steps: %7.3f %7.3f %7.3f" % (name, c[0], c[49], c[-1]))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for k, v in curves.items():
    ax.plot(range(1, len(v) + 1), v, label=k)
ax.set_yscale("log")
ax.set_xlabel("step")
ax.set_ylabel("loss on the one batch")
ax.set_title("Overfit one batch: the first test of a new network")
ax.legend()
print(labplot.save(fig, "lab03_one_batch"))

# depth against width, at about the same number of parameters
print("\nperceptrons of about 270,000 parameters, 6 epochs each (Adam, lr 1e-3, batches of 128)")
budget, runs = 270000, {}
for depth in (1, 2, 4, 8):
    # params = 784 w + w + (depth - 1)(w^2 + w) + 10 w + 10: solve for w
    a, b, c = depth - 1, 784 + 1 + (depth - 1) + 10, 10 - budget
    w = int(round(-c / b if a == 0 else (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)))
    dl.seed(0)
    m = F.mlp(depth, w).to(dev)
    opt = torch.optim.Adam(m.parameters(), lr=1e-3)
    hist = T.fit(m, tr, va, opt, nn.CrossEntropyLoss(), dev, epochs=6, log=None)
    runs[(depth, w)] = (m, hist)
    best = max(h["val_acc"] for h in hist)
    print("depth %d, width %4d: %7d parameters; val acc after each epoch %s; best %.4f; %.1f s an epoch" % (
        depth, w, dl.count_params(m), " ".join("%.3f" % h["val_acc"] for h in hist), best,
        sum(h["seconds"] for h in hist) / len(hist)))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for (depth, w), (m, hist) in runs.items():
    ax.plot([h["epoch"] for h in hist], [h["val_acc"] for h in hist], marker="o", label="depth %d, width %d" % (depth, w))
ax.set_xlabel("epoch")
ax.set_ylabel("validation accuracy")
ax.set_title("Same number of parameters, different depths")
ax.legend()
print(labplot.save(fig, "lab03_depth_width"))

# training speed against batch size
print("\nimages per second while training mlp(2, 256) on %s" % dev)
bs_list, speeds = [8, 32, 128, 512, 2048], []
for bs in bs_list:
    ld = F.make_loaders(batch=bs, seed=0)[0]
    dl.seed(0)
    speeds.append(F.images_per_second(F.mlp(2, 256), ld, dev, batches=max(5, 4096 // bs)))
    print("batch %5d: %9.0f images per second" % (bs, speeds[-1]))
fig, ax = plt.subplots(figsize=(6.0, 3.6))
ax.plot(bs_list, speeds, marker="o")
ax.set_xscale("log", base=2)
ax.set_xlabel("batch size")
ax.set_ylabel("images per second")
ax.set_title("Training speed of mlp(2, 256) on %s" % dev.type.upper())
print(labplot.save(fig, "lab03_batch_speed"))

# the mistakes of the best network
(depth, w), (m, hist) = max(runs.items(), key=lambda kv: max(h["val_acc"] for h in kv[1][1]))
xv, yv = va.dataset.tensors
pred = F.predict(m, xv, dev)
C = F.confusion(yv, pred)
print("\nbest: depth %d, width %d; validation accuracy %.4f" % (depth, w, float((pred == yv).float().mean())))
print("accuracy by class: " + ", ".join("%s %.2f" % (n, C[i, i].item() / C[i].sum().item())
                                        for i, n in enumerate(dl.FASHION_CLASSES)))
off = C.clone()
off.fill_diagonal_(0)
top = torch.topk(off.flatten(), 4)
for v, i in zip(top.values.tolist(), top.indices.tolist()):
    print("  %4d %s taken for %s" % (v, dl.FASHION_CLASSES[i // 10], dl.FASHION_CLASSES[i % 10]))
fig, ax = plt.subplots(figsize=(6.4, 5.4))
ax.imshow(C.numpy(), cmap="Blues")
ax.grid(False)
for i in range(10):
    for j in range(10):
        ax.text(j, i, str(C[i, j].item()), ha="center", va="center", fontsize=7,
                color="white" if C[i, j] > C.max() / 2 else "black")
ax.set_xticks(range(10), dl.FASHION_CLASSES, rotation=60, ha="right", fontsize=8)
ax.set_yticks(range(10), dl.FASHION_CLASSES, fontsize=8)
ax.set_xlabel("predicted class")
ax.set_ylabel("true class")
ax.set_title("Confusion matrix, 10,000 validation images")
print(labplot.save(fig, "lab03_confusion"))
