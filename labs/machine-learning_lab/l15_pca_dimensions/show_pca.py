"""show_pca.py (Lab 15): scree, a biplot, maps by PCA, t-SNE and UMAP, distance contrast, and useless columns."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.spatial.distance import cdist  # noqa: E402
from sklearn.cluster import DBSCAN  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import pca as P  # noqa: E402

labplot.setup()
p = labdata.load_release()
d, Z = P.frames(p)
V, r = P.pca_by_svd(Z)
print("explained variance ratio:", r.round(3), "cumulative:", np.cumsum(r).round(3))
print(P.loadings(Z, 3).round(2).to_string())
fig, axs = plt.subplots(1, 2, figsize=(10, 4.0), gridspec_kw={"width_ratios": [1, 1.4]})
ax = axs[0]
ax.bar(range(1, 8), r, color=labplot.PALETTE[0], label="each component")
ax.plot(range(1, 8), np.cumsum(r), marker="o", color=labplot.PALETTE[3], label="cumulative")
ax.axhline(0.9, color="#999999", ls="--", lw=1)
ax.set_xlabel("component")
ax.set_ylabel("share of variance")
ax.set_title("scree")
ax.legend(fontsize=8)
ax = axs[1]
m = PCA(2).fit(Z)
S = m.transform(Z)
flip = np.sign(P.loadings(Z, 2).to_numpy()[:, 0] / m.components_[:, 0])
S = S * flip
groups = ["Beverages", "Sugary snacks", "Salty snacks", "Fats and sauces", "Milk and dairy products"]
g = d["food_group"].astype(str).to_numpy()
ax.scatter(S[:, 0], S[:, 1], s=3, color="#cccccc", label="other or unknown")
for name in groups:
    k = g == name
    ax.scatter(S[k, 0], S[k, 1], s=4, alpha=0.6, color=labplot.GROUP_COLOURS[name], label=name)
L = P.loadings(Z, 2).to_numpy()
for j, f in enumerate(P.FEATURES):
    ax.annotate("", xy=(3.2 * L[0, j], 3.2 * L[1, j]), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color="black", lw=1))
    x, y, ha = {"energy_kcal": (1.93, 0.55, "left"), "fat": (2.05, -1.2, "center"),
                "saturated_fat": (0.95, -1.25, "center"), "carbohydrates": (1.35, 2.2, "center"),
                "sugars": (0.0, 2.35, "center"), "protein": (1.05, -0.22, "center"), "salt": (0.2, -0.5, "center")}[f]
    ax.text(x, y, f, fontsize=7, ha=ha, va="center",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
ax.set_xlabel("PC1 (%.0f%%)" % (100 * r[0]))
ax.set_ylabel("PC2 (%.0f%%)" % (100 * r[1]))
ax.set_title("biplot: products and the seven features")
ax.legend(fontsize=6, markerscale=3, loc="upper left", frameon=True, framealpha=0.9, edgecolor="none")
print(labplot.save(fig, "lab15_pca"))

i = P.sample(Z)
S = Z[i]
maps = {"PCA": S @ P.loadings(Z, 2).to_numpy().T}                 # the plane of the biplot
for perplexity, M in P.tsne_maps(S, [5, 30, 100]).items():
    maps["t-SNE, perplexity %d" % perplexity] = M
for n_neighbors in (15, 50):
    maps["UMAP, n_neighbors %d" % n_neighbors] = P.umap_map(S, n_neighbors)
print("share of the 10 nearest neighbours kept by a map of %d products" % len(S))
for name, M in maps.items():
    print("%-22s %s" % (name, "-" if M is None else "%.2f" % P.neighbours_kept(S, M)))
M = maps["t-SNE, perplexity 30"]                       # are the gaps of the map also in the data?
island = DBSCAN(eps=3, min_samples=5).fit_predict(M)
away = np.array([cdist(S[island == a], S[(island != a) & (island >= 0)]).min() for a in range(island.max() + 1)])
print("islands on the t-SNE map with perplexity 30: %d" % len(away))
print("in the data, from an island to the nearest product of another island: from %.2f to %.2f; below 1.0 for %d of %d"
      % (away.min(), away.max(), np.sum(away < 1), len(away)))
fig, axs = plt.subplots(2, 3, figsize=(10, 6.4))
for ax, (name, M) in zip(axs.ravel(), maps.items()):
    ax.set_title(name, fontsize=9)
    ax.set_xticks([])
    ax.set_yticks([])
    if M is None:
        ax.text(0.5, 0.5, "umap-learn is not installed", ha="center", transform=ax.transAxes, fontsize=8)
        continue
    ax.scatter(M[:, 0], M[:, 1], s=3, color="#cccccc", label="other or unknown")
    for group in groups:
        k = g[i] == group
        ax.scatter(M[k, 0], M[k, 1], s=5, color=labplot.GROUP_COLOURS[group], label=group)
handles, names = axs[0, 0].get_legend_handles_labels()
fig.legend(handles, names, loc="outside lower center", ncols=6, fontsize=8, markerscale=3)
print(labplot.save(fig, "lab15_maps"))
ds = [1, 2, 3, 5, 10, 20, 50, 100, 200, 500, 1000]
c = P.distance_contrast(ds)
G = labdata.complete(labdata.split(p)[0], P.FEATURES)
G = G[G["nova_group"].notna()]
nz = P.knn_with_noise(G[P.FEATURES], (G["nova_group"] == 4).astype(int), [0, 2, 5, 10, 20, 50, 100])
print(c.round(3).to_string())
print(nz.round(3).to_string())
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
axs[0].plot(c.index, c.values, marker="o")
axs[0].set_xscale("log")
axs[0].set_yscale("log")
axs[0].set_xlabel("dimension d (log scale)")
axs[0].set_ylabel("(farthest - nearest) / nearest")
axs[0].set_title("distances lose their contrast")
axs[1].plot(nz.index, nz.values, marker="s", color=labplot.PALETTE[3])
axs[1].axhline((G["nova_group"] == 4).mean(), color="#999999", ls="--", lw=1)
axs[1].text(100, (G["nova_group"] == 4).mean() + 0.005, "always 'NOVA 4'", ha="right", va="bottom", fontsize=8)
axs[1].set_xlabel("useless random columns added")
axs[1].set_ylabel("5-fold accuracy, k-NN")
axs[1].set_title("noise columns drown the signal")
print(labplot.save(fig, "lab15_curse"))
