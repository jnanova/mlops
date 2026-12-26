"""show_svm.py (Lab 11): the margin for two values of C, the rings, and the C-gamma heat map."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.inspection import DecisionBoundaryDisplay  # noqa: E402
from sklearn.svm import SVC  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402
import svm as S  # noqa: E402

labplot.setup()
p = labdata.load_release()
X, y = S.snack_frames(p)
fig, axs = plt.subplots(1, 3, figsize=(11, 3.6))
for ax, C in zip(axs[:2], (0.01, 1.0)):
    m = S.linear_svm(X, y, C)
    Z = m[0].transform(X)
    DecisionBoundaryDisplay.from_estimator(m[-1], Z, response_method="decision_function", plot_method="contour",
                                           levels=[-1, 0, 1], linestyles=["--", "-", "--"], colors="black", ax=ax)
    ax.scatter(Z[:, 0], Z[:, 1], c=np.where(y == 1, labplot.PALETTE[3], labplot.PALETTE[2]), s=6, alpha=0.5)
    sv = m[-1].support_
    ax.scatter(Z[sv, 0], Z[sv, 1], s=28, facecolor="none", edgecolor="black", lw=0.6)
    w, n = S.margin_and_support(m)
    ax.set_title("C = %g: margin %.2f, %d support vectors" % (C, w, n), fontsize=9)
    ax.set_xlabel("log(1 + sugars), standardised")
axs[0].set_ylabel("log(1 + salt), standardised")
Xr, yr = mlhelp.rings(400)
mr = SVC(kernel="rbf").fit(Xr, yr)
DecisionBoundaryDisplay.from_estimator(mr, Xr, response_method="predict", alpha=0.15, cmap="coolwarm", ax=axs[2])
axs[2].scatter(Xr[:, 0], Xr[:, 1], c=np.where(yr == 1, labplot.PALETTE[3], labplot.PALETTE[0]), s=8)
axs[2].set_aspect("equal")
axs[2].set_title("two rings: the RBF kernel", fontsize=9)
print(labplot.save(fig, "lab11_margins"))
print("rings:", S.rings_three_ways())
G = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]
d = labdata.complete(labdata.split(p)[0], G)
d = d[d["nova_group"].notna()]
gs, table = S.rbf_grid(d[G], (d["nova_group"] == 4).astype(int), [0.1, 1, 10, 100], [0.01, 0.1, 1, 10])
print(table.round(3))
fig, ax = plt.subplots(figsize=(4.6, 3.6))
ax.imshow(table.values, cmap="Blues", aspect="auto", origin="lower")
ax.set_xticks(range(table.shape[1]), table.columns)
ax.set_yticks(range(table.shape[0]), table.index)
for i in range(table.shape[0]):
    for j in range(table.shape[1]):
        v = table.values[i, j]
        ax.text(j, i, "%.3f" % v, ha="center", va="center", fontsize=8,
                color="white" if v > np.median(table.values) else "black")
ax.set_xlabel("gamma (how local)")
ax.set_ylabel("C (how strict)")
ax.set_title("RBF SVM, NOVA 4: mean CV accuracy")
ax.grid(False)
print(labplot.save(fig, "lab11_grid"))
