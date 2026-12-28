"""train_recipes.py (Lab 5): ResNetS trained from random numbers on the 37 breeds twice, the same number of epochs:
once with crops and flips only, once with the recipe of this lab added (mixup or CutMix on every batch, and label
smoothing 0.1). Prints the validation accuracy after each epoch and the gap between training and validation."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

import cv  # noqa: E402
import labplot  # noqa: E402
import pets_given as P  # noqa: E402
import recipes as R  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 12))
SIZE = int(os.environ.get("SIZE", 96))
dev = cv.device()
print(cv.show_device(dev))

runs = {}
for name, kw in (("crops and flips", {}), ("+ mixup or CutMix, label smoothing 0.1",
                                          dict(mix=R.mix_either, smoothing=0.1))):
    print("\nResNetS from scratch, %s (%d epochs, %d x %d):" % (name, EPOCHS, SIZE, SIZE))
    cv.seed(5)
    net = cv.ResNetS(37).to(memory_format=torch.channels_last)
    train = P.loader("train", SIZE, True, 64, 2)
    val = P.loader("val", SIZE, False, 128, 2)
    with cv.Timer() as t:
        hist = P.fit(net, train, val, EPOCHS, lr=3e-3, wd=0.05, dev=dev, **kw)
    tr = P.evaluate(net, P.loader("train", SIZE, False, 128, 2), dev)[0]
    hist["train_acc"] = tr
    runs[name] = hist
    print("  %.0f s; accuracy on the training images %.3f, on the validation images %.3f (gap %.3f)"
          % (t.seconds, tr, hist["val_acc"][-1], tr - hist["val_acc"][-1]))

fig, ax = plt.subplots(figsize=(5.8, 3.0))
for (name, h), mk, ls in zip(runs.items(), "os", ("-", "--")):
    ax.plot(range(1, EPOCHS + 1), h["val_acc"], marker=mk, ms=3, ls=ls, label=name)
ax.set_xlabel("epoch")
ax.set_ylabel("validation accuracy (37 breeds)")
ax.set_title("ResNetS from scratch on 2,935 images")
ax.legend()
print(labplot.save(fig, "lab05_recipes"))
