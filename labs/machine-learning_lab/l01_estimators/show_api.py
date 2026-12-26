"""show_api.py (Lab 1): the fits of degree 1, 3 and 9 beside the truth, and the error curves."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labplot  # noqa: E402
import mlhelp  # noqa: E402
import api as A  # noqa: E402

labplot.setup()
Xtr, Xte, ytr, yte = A.make_split(20, seed=0)
grid = np.linspace(0, 1, 400).reshape(-1, 1)
fig, axs = plt.subplots(1, 3, figsize=(9.6, 3.2), sharey=True)
for ax, d in zip(axs, (1, 3, 9)):
    m = A.poly_model(d).fit(Xtr, ytr)
    ax.plot(grid, mlhelp.f_true(grid), color="#999999", lw=2, label="truth")
    ax.plot(grid, m.predict(grid), color=labplot.PALETTE[0], lw=1.6, label="fitted")
    ax.scatter(Xtr, ytr, s=16, color=labplot.PALETTE[1], zorder=3, label="training")
    ax.scatter(Xte, yte, s=22, facecolor="white", edgecolor=labplot.PALETTE[3], zorder=3, label="test")
    ax.set_ylim(-2, 2)
    ax.set_title("degree %d" % d)
    ax.set_xlabel("x")
axs[0].set_ylabel("y")
axs[0].legend(loc="lower left", fontsize=8)
print(labplot.save(fig, "lab01_fits"))
e = A.errors_by_degree(Xtr, ytr, Xte, yte, range(1, 11))
print(e.round(3).to_string())
fig, ax = plt.subplots(figsize=(5.6, 3.4))
ax.plot(e.index, e["train"], marker="o", label="training error")
ax.plot(e.index, e["test"], marker="s", label="test error")
ax.axhline(0.3, color="#999999", ls="--", lw=1)
ax.text(10, 0.31, "noise level", ha="right", va="bottom", fontsize=8, color="#555555")
ax.set_yscale("log")
ax.set_xlabel("degree of the polynomial")
ax.set_ylabel("RMSE")
ax.legend()
print(labplot.save(fig, "lab01_errors"))
