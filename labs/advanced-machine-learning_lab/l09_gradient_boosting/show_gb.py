"""show_gb.py (Lab 9): boosting on the known curve, tree by tree; the learning rate on the food data; the absolute
loss; what the worst errors are."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import gb  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402

labplot.setup()
x, y = mlhelp.curve(80, 0.3, seed=0)
grid = np.linspace(0, 1, 300).reshape(-1, 1)
f0, trees = gb.gb_fit(x, y, 200, 0.3, 2)
fig, axs = plt.subplots(2, 4, figsize=(11.5, 4.8), sharex=True)
for j, m in enumerate([1, 3, 10, 100]):
    F = gb.gb_predict(f0, trees[:m], 0.3, x)
    axs[0, j].scatter(x, y, s=8, color="#999999")
    axs[0, j].plot(grid, mlhelp.f_true(grid.ravel()), ls="--", color="grey", lw=0.9)
    axs[0, j].plot(grid, gb.gb_predict(f0, trees[:m], 0.3, grid), color=labplot.PALETTE[0], lw=1.8)
    axs[0, j].set_title("%d tree%s" % (m, "" if m == 1 else "s"))
    axs[1, j].scatter(x, y - F, s=8, color=labplot.PALETTE[3])
    axs[1, j].axhline(0, color="grey", lw=0.8)
    axs[1, j].set_xlabel("x")
    print("%3d trees (depth 2, rate 0.3): training mean squared error %.4f" % (m, np.mean((y - F) ** 2)))
axs[0, 0].set_ylabel("model F(x)")
axs[1, 0].set_ylabel("residual y - F(x)")
print(labplot.save(fig, "lab09_curve_stages"))

p = labdata.load_release()
Xa, ya, Xv, yv = gb.frames(p)
print("%d products to fit, %d to validate" % (len(Xa), len(Xv)))
fig, ax = plt.subplots(figsize=(7.0, 3.6))
for lr, colour in zip((1.0, 0.3, 0.1, 0.03), labplot.PALETTE):
    f0, trees = gb.gb_fit(Xa, ya, 600, lr)
    ax.plot(range(1, 601), gb.staged_r2(f0, trees, lr, Xv, yv), color=colour, label="learning rate %g" % lr)
ax.set_xscale("log")
ax.set_ylim(0.3, 0.7)
ax.set_xlabel("trees (log scale)")
ax.set_ylabel("validation R squared")
ax.set_title("smaller steps: more trees, a higher peak")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab09_learning_rate"))
print(gb.lr_table(Xa, ya, Xv, yv).round(3).to_string())

f0, trees = gb.gb_fit(Xa, ya, 600, 0.1)
for m in (26, 100, 600):
    e = yv - gb.gb_predict(f0, trees[:m], 0.1, Xv)
    print("squared loss, %3d trees: mean absolute error %.3f, median %.3f" % (m, np.mean(np.abs(e)), np.median(np.abs(e))))
f0a, ta = gb.gb_fit_absolute(Xa, ya, 600, 0.1)
e = yv - gb.gb_predict(f0a, ta, 0.1, Xv)
print("absolute loss, 600 trees: mean absolute error %.3f, median %.3f" % (np.mean(np.abs(e)), np.median(np.abs(e))))
e = yv - gb.gb_predict(f0, trees[:100], 0.1, Xv)
worst = np.argsort(-np.abs(e))[:5]
print("the five largest errors (squared loss, 100 trees):")
for i in worst:
    print("  fat %5.1f  carbohydrates %4.1f  protein %4.1f  saturated fat %5.1f  predicted %5.1f" % (
        Xv[i, 0], Xv[i, 1], Xv[i, 3], yv[i], yv[i] - e[i]))
