"""show_cats.py (Lab 11): a feature cut into bins; exact against histogram boosting; num_leaves; how the naive
target mean leaks, and five ways of using the categories."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import cats as C  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
p = labdata.load_release()
A, ya, V, yv = C.frames(p)
print("%d products to fit, %d to validate; %d brands (%d with one product), %d subgroups" % (
    len(A), len(V), A["brand"].nunique(), (A["brand"].value_counts() == 1).sum(), A["group"].nunique()))
x = A["fat"].to_numpy()
edges, codes = C.quantile_bins(x, 255)
print("fat: %d distinct values cut into %d bins" % (len(np.unique(x)), len(edges) + 1))
e16, c16 = C.quantile_bins(x, 16)
g, h = ya.mean() - ya, np.ones(len(ya))
for mb in (4, 16, 64, 255):
    e, c = C.quantile_bins(x, mb)
    b, gain = C.histogram_split(c, g, h, 1.0)
    print("max_bin %3d: best split after bin %3d (fat <= %.2f), gain %.1f" % (mb, b, e[b], gain))
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
axs[0].hist(x, bins=100, color="#bbbbbb")
for v in e16:
    axs[0].axvline(v, color=labplot.PALETTE[3], lw=0.8)
axs[0].set_xlabel("fat (g per 100 g)")
axs[0].set_ylabel("products")
axs[0].set_title("16 bins at the quantiles: dense where the data are")
ct = C.category_table(A, ya, V, yv)
print(C.speed_table(A, ya, V, yv).round(3).to_string())
print(C.leaves_table(A, ya, V, yv).round(4).to_string())
one = A["brand"].map(A["brand"].value_counts()) == 1
nm = C.naive_target_mean(A["brand"], ya)
print("brands with one product: %d rows; for all of them the naive target mean equals the answer: %s" % (
    one.sum(), bool(np.allclose(nm[one.to_numpy()], ya[one.to_numpy()]))))
print(ct.round(4).to_string())
yy = np.arange(len(ct))
axs[1].barh(yy + 0.2, ct["train_R2"], height=0.4, color="#bbbbbb", label="training")
axs[1].barh(yy - 0.2, ct["R2"], height=0.4, color=labplot.PALETTE[0], label="validation")
axs[1].set_yticks(yy, ct.index, fontsize=8)
axs[1].invert_yaxis()
axs[1].set_xlim(0.5, 1.0)
axs[1].set_xlabel("R squared")
axs[1].set_title("the naive mean leaks")
axs[1].legend(fontsize=8, loc="lower right")
print(labplot.save(fig, "lab11_bins_categories"))
