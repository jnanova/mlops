"""show_density.py (Lab 14): the moons two ways, core, border and noise points, the k-distance plot."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "l13_clustering"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.cluster import DBSCAN, KMeans  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402
import clusters  # noqa: E402
import density as D  # noqa: E402

labplot.setup()
X, y = mlhelp.moons(400)
print("moons:", D.moons_ari(0.15))
fig, axs = plt.subplots(1, 3, figsize=(11, 3.3))
km = KMeans(2, n_init=10, random_state=0).fit_predict(X)
axs[0].scatter(X[:, 0], X[:, 1], c=[labplot.PALETTE[i] for i in km], s=10)
axs[0].set_title("k-means, k = 2")
db = DBSCAN(eps=0.15, min_samples=5).fit(X)
core = np.zeros(len(X), bool)
core[db.core_sample_indices_] = True
lab = db.labels_
for kind, mask, size, ec in (("core", core, 14, None), ("border", (~core) & (lab >= 0), 22, "black")):
    axs[1].scatter(X[mask, 0], X[mask, 1], c=[labplot.PALETTE[i % 8] for i in lab[mask]], s=size, edgecolor=ec,
                   lw=0.6, label=kind)
axs[1].scatter(X[lab == -1, 0], X[lab == -1, 1], c="black", s=30, marker="x", lw=1, label="noise")
axs[1].set_title("DBSCAN, eps 0.15: core, border, noise")
axs[1].legend(fontsize=7, loc="lower left")
d, Z = clusters.frames(labdata.load_release())
for k, c in ((4, 0), (9, 3), (19, 2)):
    axs[2].plot(D.k_distance(Z, k), color=labplot.PALETTE[c], label="k = %d" % k)
axs[2].set_ylim(0, 3)
axs[2].set_xlabel("products, sorted")
axs[2].set_ylabel("distance to k-th neighbour")
axs[2].set_title("k-distance plot, nutrient profiles")
axs[2].legend(fontsize=8)
for ax in axs[:2]:
    ax.set_aspect("equal")
print(labplot.save(fig, "lab14_dbscan"))
print(D.eps_scan(Z, [0.3, 0.5, 0.7, 1.0, 1.4]).round(3).to_string())
lab = DBSCAN(eps=1.0, min_samples=10).fit_predict(Z)
print("energy label disagrees:", {k: round(v, 3) for k, v in D.noise_and_labels(d, lab).items()})
noise = d[lab == -1].assign(atwater=9 * d["fat"] + 4 * d["carbohydrates"] + 4 * d["protein"])
odd = noise[D.energy_disagrees(d)[lab == -1]]
print(odd[["product_name", "energy_kcal", "atwater"]].head(8).to_string(index=False))
h = D.hdbscan_labels(Z, 50)
print("HDBSCAN: %d clusters, noise %.3f" % (h.max() + 1, np.mean(h == -1)))
