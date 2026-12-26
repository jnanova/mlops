"""Tests of pca.py (Lab 15). Run: make test (or python3 test_pca.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import pca as P  # noqa: E402

p = labdata.load_release()
d, Z = P.frames(p)

# 15.1
V, r = P.pca_by_svd(Z)
ref = PCA().fit(Z)
check(np.allclose(r, ref.explained_variance_ratio_), "the same explained variance ratios as PCA")
check(np.allclose(np.abs(V), np.abs(ref.components_), atol=1e-8), "the same components, up to sign")
check(np.allclose(V @ V.T, np.eye(7)), "orthonormal")

# 15.2
k90 = P.components_for(Z, 0.9)
check(3 <= k90 <= 5, "three to five components carry 90% of the variance")
check_eq(P.components_for(Z, 1.0), 7, "all of it needs all seven")

# 15.3
L = P.loadings(Z, 3)
check_eq(L.shape, (3, 7), "three components, seven features")
check(np.allclose((L ** 2).sum(axis=1), 1), "each component has length 1")
check(all(L.loc[i].abs().idxmax() == L.loc[i].idxmax() for i in L.index), "the largest entry of each is positive")

# 15.4
e = P.reconstruction_mse(Z, [1, 3, 5, 7])
check(e.is_monotonic_decreasing and e[7] < 1e-20, "more components, less lost; all seven lose nothing")
check(abs(e[1] - (1 - r[0]) * Z.var(axis=0).sum() / 7) < 1e-6, "what is lost is the variance of the dropped components")

# 15.5
G = labdata.complete(labdata.split(p)[0], P.FEATURES)
G = G[G["nova_group"].notna()]
acc = P.knn_after_pca(G[P.FEATURES], (G["nova_group"] == 4).astype(int), [1, 3, 7])
check(acc[1] < acc[3] <= acc[7] + 0.01, "one component is too few; three come close to all seven")

# 15.6
flat = np.arange(10.0).reshape(-1, 1) ** 1.1                 # ten numbers on a line, wider and wider apart
check_eq(P.neighbours_kept(flat, 3 * flat + 5, 3), 1.0, "a map that only moves and stretches keeps every neighbour")
S = Z[P.sample(Z, 500)]
two = PCA(2).fit_transform(S)
kept = P.neighbours_kept(S, two)
check(P.neighbours_kept(S, S[:, ::-1]) == 1.0, "the order of the features does not matter")
check(0.1 < kept < 0.6, "two principal components keep some of the ten nearest neighbours, not most")

# 15.7
maps = P.tsne_maps(S, [5, 30])
check_eq(sorted(maps), [5, 30], "one map for each perplexity")
check(all(m.shape == (500, 2) for m in maps.values()), "one point in the plane for each product")
check(P.neighbours_kept(S, maps[30]) > kept + 0.1, "t-SNE keeps more neighbours than two principal components")

# 15.8
c = P.distance_contrast([2, 10, 100, 1000])
check(c.is_monotonic_decreasing, "contrast falls as dimension grows")
check(c[2] > 20 and c[1000] < 0.5, "in 2-D the nearest point is much nearer; in 1000-D all are about equally far")

# given: useless columns
n = P.knn_with_noise(G[P.FEATURES], (G["nova_group"] == 4).astype(int), [0, 7, 50])
check(n[0] > n[7] > n[50], "every block of useless columns costs accuracy")
check(n[50] < 0.7, "with 50 of them k-NN is little better than guessing NOVA 4")
report("test_pca")
