"""show_regularise.py (Lab 5): a network of 670,000 parameters on 2,000 training images, alone and with weight
decay, dropout, augmentation and all three; early stopping; and what the augmented images look like."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

import dl  # noqa: E402
import images  # noqa: E402
import labplot  # noqa: E402
import regularise as R  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
print("the network: %d parameters; %d training images (200 of each class); 10,000 validation images" % (
    dl.count_params(R.net()), R.N_TRAIN))

configs = [("none", {}), ("weight decay 1.0", {"wd": 1.0}), ("dropout 0.5", {"p_drop": 0.5}),
           ("augmentation", {"augment": True}), ("all three", {"wd": 1.0, "p_drop": 0.5, "augment": True})]
print("\n60 epochs each (AdamW, lr 1e-3); accuracies at the end and at the epoch of the lowest validation loss")
print("%-17s %9s %9s %9s %9s %14s" % ("", "train acc", "val acc", "val loss", "min loss", "val acc there"))
hists = {}
for name, cfg in configs:
    _, h, _ = R.run(cfg, epochs=60, dev=dev)
    hists[name] = h
    b = min(h, key=lambda r: r["val_loss"])
    print("%-17s %9.3f %9.3f %9.3f %9.3f %9.3f (ep %2d)" % (name, h[-1]["train_acc"], h[-1]["val_acc"],
                                                             h[-1]["val_loss"], b["val_loss"], b["val_acc"], b["epoch"]))

fig, axs = plt.subplots(1, 2, figsize=(11.0, 3.8))
for i, (name, h) in enumerate(hists.items()):
    e = [r["epoch"] for r in h]
    c = labplot.PALETTE[i]
    axs[0].plot(e, [r["train_loss"] for r in h], color=c, ls="--", lw=1)
    axs[0].plot(e, [r["val_loss"] for r in h], color=c, label=name)
    axs[1].plot(e, [r["val_acc"] for r in h], color=c, label=name)
axs[0].set_yscale("log")
axs[0].set_xlabel("epoch")
axs[0].set_ylabel("loss (dashed: training)")
axs[0].set_title("2,000 images: the training loss goes to zero")
axs[1].set_xlabel("epoch")
axs[1].set_ylabel("validation accuracy")
axs[1].set_title("Validation accuracy")
axs[1].legend()
print(labplot.save(fig, "lab05_curves"))

_, h, stopped = R.run({}, epochs=60, dev=dev, patience=5)
b = min(h, key=lambda r: r["val_loss"])
print("\nearly stopping (patience 5), no other regulariser: stopped after epoch %s; best epoch %d with val loss %.3f "
      "and val acc %.3f; %d epochs of training instead of 60" % (stopped, b["epoch"], b["val_loss"], b["val_acc"],
                                                                 len(h)))

tr, _ = images.loaders(batch=16, n_train=R.N_TRAIN, train_shuffle=False)
xb = next(iter(tr))[0][:8]
g = torch.Generator().manual_seed(3)
rows = [xb] + [R.shift_flip(xb, 2, g) for _ in range(3)]
fig, ax = plt.subplots(figsize=(8.0, 4.2))
images.show_grid(ax, torch.cat(rows), n_cols=8)
ax.set_title("Top row: eight training images; below: three augmented copies of each", fontsize=9)
print(labplot.save(fig, "lab05_augmented"))
