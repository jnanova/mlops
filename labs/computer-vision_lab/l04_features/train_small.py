"""train_small.py (Lab 4): the small network of step 4.7 trained from random numbers on the 2,935 training images of
the 37 breeds (96 x 96, random crops and flips), measured on the 745 validation images, breeds and species."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

import cv  # noqa: E402
import labplot  # noqa: E402
import petsdata as P  # noqa: E402
import smallnet as S  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 12))

cv.seed(4)
dev = cv.device()
print(cv.show_device(dev))
net = S.small_net(37)
print("small_net: %d parameters" % cv.count_params(net))
train = P.loader("train", 96, True, 64, 2)
val = P.loader("val", 96, False, 128, 2)
with cv.Timer() as t:
    hist = P.fit(net, train, val, EPOCHS, lr=3e-3, wd=0.05, dev=dev)
acc, pred, ys, _ = P.evaluate(net, val, dev)
sp = (P.species_of(pred) == P.species_of(ys)).float().mean().item()
print("after %d epochs (%.0f s): breeds %.3f, species (from the breed guessed) %.3f on the validation images"
      % (EPOCHS, t.seconds, acc, sp))
tracc = P.evaluate(net, P.loader("train", 96, False, 128, 2), dev)[0]
print("the same network on its own training images (test-time crops): breeds %.3f" % tracc)

fig, ax = plt.subplots(figsize=(5.6, 3.0))
ep = range(1, EPOCHS + 1)
ax.plot(ep, hist["loss"], marker="o", ms=3, label="training loss")
ax.set_xlabel("epoch")
ax.set_ylabel("loss")
ax2 = ax.twinx()
ax2.plot(ep, hist["val_acc"], marker="s", ms=3, ls="--", color=labplot.PALETTE[3], label="validation accuracy")
ax2.set_ylabel("validation accuracy (breeds)")
ax2.set_ylim(0, max(0.5, max(hist["val_acc"]) + 0.05))
ax2.grid(False)
ax.legend(loc="upper left")
ax2.legend(loc="upper right")
ax.set_title("A small network from scratch on 2,935 pet images")
print(labplot.save(fig, "lab04_small"))
