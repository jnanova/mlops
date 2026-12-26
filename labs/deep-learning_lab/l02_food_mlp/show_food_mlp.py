"""show_food_mlp.py (Lab 2): logistic regression and two networks on NOVA 4, trained by your loop; why the loss
takes logits; and a checkpoint saved and loaded."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402

import dl  # noqa: E402
import food_mlp as F  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
tr, va = F.tables()
stats = F.fit_stats(tr)
train_ds, val_ds = F.FoodTable(tr, stats), F.FoodTable(va, stats)
print("training rows %d (NOVA 4: %.3f), validation rows %d (NOVA 4: %.3f)" % (
    len(train_ds), float(train_ds.y.mean()), len(val_ds), float(val_ds.y.mean())))
print("gaps in the training rows, by nutrient:", ", ".join(
    "%s %d" % (n, int(train_ds.X[:, 7 + i].sum())) for i, n in enumerate(F.NUTRIENTS)))
vl = DataLoader(val_ds, batch_size=256)
lossf = nn.BCEWithLogitsLoss()

runs = {}
for name, hidden in (("logistic regression", ()), ("MLP 64-64", (64, 64)), ("MLP 256-256", (256, 256))):
    dl.seed(0)
    tl = DataLoader(train_ds, batch_size=64, shuffle=True, generator=torch.Generator().manual_seed(0))
    m = F.MLP(14, hidden).to(dev)
    opt = torch.optim.Adam(m.parameters(), lr=1e-3)
    t0 = time.perf_counter()
    hist = F.fit(m, tl, vl, opt, lossf, dev, epochs=40)
    secs = time.perf_counter() - t0
    b = min(hist, key=lambda h: h["val_loss"])
    runs[name] = (m, hist)
    print("%-20s %6d parameters: best val loss %.4f at epoch %2d (val acc %.3f); %.1f s for 40 epochs" % (
        name, dl.count_params(m), b["val_loss"], b["epoch"], b["val_acc"], secs))

fig, axs = plt.subplots(1, 2, figsize=(11.0, 3.8))
for i, (name, (m, hist)) in enumerate(runs.items()):
    e = [h["epoch"] for h in hist]
    c = labplot.PALETTE[i]
    axs[0].plot(e, [h["train_loss"] for h in hist], color=c, ls="--", lw=1)
    axs[0].plot(e, [h["val_loss"] for h in hist], color=c, label=name)
    axs[1].plot(e, [h["val_acc"] for h in hist], color=c, label=name)
axs[0].set_xlabel("epoch")
axs[0].set_ylabel("loss (dashed: training)")
axs[0].set_title("Cross-entropy, training and validation")
axs[1].set_xlabel("epoch")
axs[1].set_ylabel("validation accuracy")
axs[1].set_title("Accuracy on the 1,192 validation products")
axs[1].legend()
print(labplot.save(fig, "lab02_curves"))

# Why the loss takes logits: a confident, wrong prediction
z = torch.tensor([-120.0, -30.0, 0.0, 30.0])
y = torch.ones(4)
naive = nn.BCELoss(reduction="none")(torch.sigmoid(z), y) + 0.0     # + 0.0 turns -0.0 into 0.0
safe = nn.BCEWithLogitsLoss(reduction="none")(z, y)
print("\nlogit z, label 1:          " + "  ".join("%8.1f" % v for v in z))
print("BCELoss(sigmoid(z)):       " + "  ".join("%8.3f" % v for v in naive))
print("BCEWithLogitsLoss(z):      " + "  ".join("%8.3f" % v for v in safe))

m = runs["MLP 64-64"][0]
os.makedirs("out", exist_ok=True)
F.save(m, "out/nova_mlp.pt")
m2 = F.load("out/nova_mlp.pt").to(dev)
xb = val_ds.X[:256].to(dev)
same = torch.equal(m.eval()(xb), m2(xb))
print("\ncheckpoint out/nova_mlp.pt: %d bytes; the loaded network gives the same logits: %s" % (
    os.path.getsize("out/nova_mlp.pt"), same))
