"""show_clusters.py (Lab 13): elbow and silhouette, cluster profiles, a dendrogram."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.cluster.hierarchy import dendrogram, linkage  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import clusters as K  # noqa: E402

labplot.setup()
d, Z = K.frames(labdata.load_release())
t = K.k_scan(Z, range(2, 11))
print(t.round(3).to_string())
fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.2))
axs[0].plot(t.index, t["inertia"], marker="o")
axs[0].set_title("inertia (within-cluster sum of squares)")
axs[1].plot(t.index, t["silhouette"], marker="s", color=labplot.PALETTE[1])
axs[1].set_title("mean silhouette")
for ax in axs:
    ax.set_xlabel("k")
print(labplot.save(fig, "lab13_choose_k"))
lab = KMeans(6, n_init=10, random_state=0).fit_predict(Z)
print(K.profile(d, lab).round(2).to_string())
Zs = Z[np.random.default_rng(1).choice(len(Z), 400, replace=False)]
print("cophenetic:", {k: round(v, 3) for k, v in K.cophenetic_by_method(Zs).items()})
fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.6))
for ax, m in zip(axs, ("ward", "single")):
    dendrogram(linkage(Zs, m), ax=ax, no_labels=True, color_threshold=None if m == "ward" else 0,
               above_threshold_color="#777777")
    ax.set_title("%s linkage, 400 products" % m)
    ax.set_ylabel("merge height")
    ax.grid(False)
print(labplot.save(fig, "lab13_dendrograms"))
