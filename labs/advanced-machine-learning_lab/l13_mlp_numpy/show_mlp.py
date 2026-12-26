"""show_mlp.py (Lab 13): the gradient check; a network learning the two moons, drawn as its boundary after more and
more epochs; and the network against logistic regression on NOVA 4, for a few sizes of the hidden layer."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402
import mlp  # noqa: E402

labplot.setup()
Xm, ym = mlhelp.moons(400, noise=0.15, seed=0)
P = mlp.init(2, 16, seed=0)
print("gradient check on the moons: largest relative difference %.1e" % mlp.grad_check(P, Xm[:40], ym[:40]))

stops = [1, 10, 50, 300]
fig, axs = plt.subplots(1, 5, figsize=(14.0, 3.0))
gx, gy = np.meshgrid(np.linspace(-1.6, 2.6, 160), np.linspace(-1.1, 1.6, 120))
grid = np.column_stack([gx.ravel(), gy.ravel()])
for ax, e in zip(axs, stops):
    Pe, he = mlp.train(Xm, ym, hidden=16, lr=0.5, epochs=e, batch=32, seed=0)
    pr = mlp.forward(Pe, grid)[0].reshape(gx.shape)
    ax.contourf(gx, gy, pr, levels=[0, 0.5, 1], colors=["#d6e6f4", "#f8dcc8"], alpha=0.9)
    ax.contour(gx, gy, pr, levels=[0.5], colors="black", linewidths=1)
    ax.scatter(Xm[:, 0], Xm[:, 1], c=[labplot.PALETTE[0] if v == 0 else labplot.PALETTE[3] for v in ym], s=6)
    acc = np.mean(mlp.predict(Pe, Xm) == ym)
    ax.set_title("after %d epoch%s: %.0f%%" % (e, "" if e == 1 else "s", 100 * acc), fontsize=10)
    ax.set_xticks([])
    ax.set_yticks([])
    print("epochs %3d: loss %.3f, accuracy %.3f" % (e, he[-1], acc))
axs[4].plot(np.arange(1, len(he) + 1), he, color=labplot.PALETTE[0])
axs[4].set_xscale("log")
axs[4].set_xlabel("epoch")
axs[4].set_ylabel("training loss")
axs[4].set_title("the loss, 300 epochs", fontsize=10)
print(labplot.save(fig, "lab13_moons_epochs"))

p = labdata.load_release()
Xa, ya, Xv, yv = mlp.frames_nova(p)
lr_acc = LogisticRegression().fit(Xa, ya).score(Xv, yv)
print("NOVA 4: %d products to fit, %d to validate; share of NOVA 4 in V %.3f; logistic regression %.3f" % (
    len(ya), len(yv), np.mean(yv), lr_acc))
for h in (4, 16, 32, 64):
    t = time.time()
    Pn, hn = mlp.train(Xa, ya, hidden=h, lr=0.1, epochs=100, batch=32, seed=0)
    print("hidden %2d: training loss %.3f, validation accuracy %.3f (%.1f s)" % (
        h, hn[-1], np.mean(mlp.predict(Pn, Xv) == yv), time.time() - t))
