"""show_ada.py (Lab 8): AdaBoost on two moons, round by round, with the weights drawn as point sizes; the first
stumps on the food data; training and validation error with the bound; noisy labels."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.tree import DecisionTreeClassifier  # noqa: E402

import ada  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402

labplot.setup()
X, y01 = mlhelp.moons(200, noise=0.15, seed=0)
y = 2 * y01 - 1
g0, g1 = np.meshgrid(np.linspace(-1.6, 2.6, 200), np.linspace(-1.1, 1.6, 150))
G = np.c_[g0.ravel(), g1.ravel()]
fig, axs = plt.subplots(1, 4, figsize=(11.5, 2.9), sharey=True)
w = np.full(200, 1 / 200)
stumps, alphas = [], []
for m in range(1, 101):
    h = DecisionTreeClassifier(max_depth=1, random_state=0).fit(X, y, sample_weight=w)
    pred = h.predict(X)
    err = w[pred != y].sum()
    a = 0.5 * np.log((1 - err) / err)
    stumps.append(h)
    alphas.append(a)
    w = w * np.exp(-a * y * pred)
    w /= w.sum()
    if m in (1, 3, 10, 100):
        ax = axs[[1, 3, 10, 100].index(m)]
        F = ada.adaboost_predict(stumps, alphas, G).reshape(g0.shape)
        ax.contourf(g0, g1, F, levels=[-2, 0, 2], colors=["#cfe3f3", "#f6d9c4"])
        ax.scatter(X[:, 0], X[:, 1], s=4000 * w, c=np.array([labplot.PALETTE[0], labplot.PALETTE[3]])[y01],
                   edgecolors="black", linewidths=0.3)
        ax.set_title("after %d round%s" % (m, "" if m == 1 else "s"))
        ax.set_xlabel("x1")
axs[0].set_ylabel("x2")
print(labplot.save(fig, "lab08_moons_rounds"))

p = labdata.load_release()
Xa, ya, Xv, yv = ada.frames(p)
print("%d products to fit, %d to validate; D or E: %.3f" % (len(Xa), len(Xv), np.mean(ya == 1)))
stumps, alphas, errs = ada.adaboost(Xa, ya, 300)
for m in range(6):
    t = stumps[m].tree_
    print("round %d: %-13s <= %7.2f   weighted error %.3f   alpha %.3f" % (
        m + 1, ada.FEATURES[t.feature[0]], t.threshold[0], errs[m], alphas[m]))
ea, ev = ada.staged_errors(stumps, alphas, Xa, ya, Xv, yv)
bound = np.cumprod([2 * np.sqrt(e * (1 - e)) for e in errs])
for m in (1, 10, 50, 100, 300):
    print("%3d stumps: training error %.3f, validation error %.3f, bound %.3f" % (m, ea[m - 1], ev[m - 1], bound[m - 1]))
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
r = np.arange(1, 301)
axs[0].plot(r, ea, label="training error")
axs[0].plot(r, ev, label="validation error")
axs[0].plot(r, bound, ls="--", color="grey", label="bound on training error")
axs[0].set_xscale("log")
axs[0].set_ylim(0, 0.6)
axs[0].set_xlabel("rounds (log scale)")
axs[0].set_ylabel("error rate")
axs[0].set_title("AdaBoost on the food data")
axs[0].legend(fontsize=8)
axs[1].plot(r, errs, lw=0.8)
axs[1].axhline(0.5, color="grey", ls="--", lw=0.8)
axs[1].set_xscale("log")
axs[1].set_xlabel("round (log scale)")
axs[1].set_ylabel("weighted error of the new stump")
axs[1].set_title("later stumps face harder weights")
print(labplot.save(fig, "lab08_staged_errors"))
for share in (0.0, 0.05, 0.1, 0.2):
    if share:
        print("labels flipped %.0f%%: weight on them after 100 rounds %.3f" % (100 * share, ada.flipped_weight(Xa, ya, 100, share)))
