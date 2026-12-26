"""show_initnorm.py (Lab 4): the spread of the activations and of the gradients through twenty layers, for four
starts and two activations; then twenty-layer networks trained on Fashion-MNIST from a bad start, from He's start,
and with batch or layer normalisation."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402
import images  # noqa: E402
import initnorm as I  # noqa: E402
import labplot  # noqa: E402
import train as T  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
tr, va = images.loaders(batch=128, seed=0)
xb, yb = next(iter(tr))
xb = torch.cat([xb] + [next(iter(tr))[0] for _ in range(3)])[:512]
yb = torch.randint(0, 10, (512,), generator=torch.Generator().manual_seed(0))

print("\nsd of the activations after layers 1, 5, 10, 15, 20 (512 training images, width 256)")
fig, axs = plt.subplots(1, 2, figsize=(11.0, 3.8), sharey=True)
for ax, act in zip(axs, ("tanh", "relu")):
    for i, s in enumerate(I.SCHEMES):
        dl.seed(0)
        sds = I.activation_sds(I.deep_mlp(20, 256, act, s), xb)
        ax.plot(range(1, 21), sds, marker="o", ms=3, label=s, color=labplot.PALETTE[i])
        print("%-5s %-8s " % (act, s) + " ".join("%9.2e" % sds[k] for k in (0, 4, 9, 14, 19)))
    ax.set_yscale("log")
    ax.set_xlabel("hidden layer")
    ax.set_title("%s activations" % act)
axs[0].set_ylabel("standard deviation of the activations")
axs[1].legend(title="start")
print(labplot.save(fig, "lab04_activation_sds"))

print("\nsd of the weight gradients of layers 1, 5, 10, 15, 20 and the output (relu, random labels)")
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for i, s in enumerate(("xavier", "he")):
    for norm, ls in ((None, "-"), ("batch", "--")):
        dl.seed(0)
        g = I.grad_sds(I.deep_mlp(20, 256, "relu", s, norm), xb, yb)
        ax.plot(range(1, 22), g, ls=ls, marker="o", ms=3, color=labplot.PALETTE[i + 2 * (norm is not None)],
                label="%s%s" % (s, "" if norm is None else " + batch norm"))
        print("%-20s " % (s + ("" if norm is None else " + batch norm")) +
              " ".join("%9.2e" % g[k] for k in (0, 4, 9, 14, 19, 20)))
ax.set_yscale("log")
ax.set_xlabel("layer (21 = output)")
ax.set_ylabel("sd of the weight gradient")
ax.set_title("Gradients through twenty ReLU layers")
ax.legend()
print(labplot.save(fig, "lab04_grad_sds"))

print("\ntwenty hidden layers of 128 ReLU units, SGD with momentum 0.9, lr 0.01, 4 epochs")
runs = {}
for name, scheme, norm in (("xavier, no norm", "xavier", None), ("he, no norm", "he", None),
                           ("xavier + batch norm", "xavier", "batch"), ("xavier + layer norm", "xavier", "layer")):
    dl.seed(0)
    m = I.deep_mlp(20, 128, "relu", scheme, norm).to(dev)
    opt = torch.optim.SGD(m.parameters(), lr=0.01, momentum=0.9)
    hist = T.fit(m, tr, va, opt, nn.CrossEntropyLoss(), dev, epochs=4, log=None)
    runs[name] = hist
    print("%-22s train loss %s; val acc %s" % (name, " ".join("%.3f" % h["train_loss"] for h in hist),
                                               " ".join("%.3f" % h["val_acc"] for h in hist)))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for name, hist in runs.items():
    ax.plot([h["epoch"] for h in hist], [h["val_acc"] for h in hist], marker="o", label=name)
ax.set_xlabel("epoch")
ax.set_ylabel("validation accuracy")
ax.set_title("Twenty layers deep: the start and normalisation")
ax.legend()
print(labplot.save(fig, "lab04_deep_training"))
