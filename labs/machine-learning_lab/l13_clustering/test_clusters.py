"""Tests of clusters.py (Lab 13). Run: make test (or python3 test_clusters.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import clusters as K  # noqa: E402

d, Z = K.frames(labdata.load_release())
check_eq(Z.shape, (6402, 7), "6,402 training products with all seven numbers")

# 13.1
centres, labels, inertia = K.lloyd(Z, 4, seed=0)
start = Z[np.random.default_rng(0).choice(len(Z), 4, replace=False)]
km = KMeans(4, init=start, n_init=1, max_iter=100, tol=0).fit(Z)
check(abs(inertia - km.inertia_) / km.inertia_ < 1e-6, "the same inertia as KMeans from the same start")
check_eq(sorted(np.bincount(labels).tolist()), sorted(np.bincount(km.labels_).tolist()), "the same cluster sizes")
check(K.lloyd(Z, 4, seed=0, iters=1)[2] > inertia, "more rounds, lower inertia")

# 13.2
t = K.k_scan(Z, [2, 3, 4, 6, 8])
check_eq(list(t.columns), ["inertia", "silhouette"], "the columns")
check(t["inertia"].is_monotonic_decreasing, "inertia always falls as k grows: it cannot choose k alone")
check(t["silhouette"].between(0.15, 0.6).all(), "silhouettes of overlapping groups")

# 13.3
lab = KMeans(6, n_init=10, random_state=0).fit_predict(Z)
pr = K.profile(d, lab)
check_eq(len(pr), 6, "six clusters")
check_eq(int(pr["n"].sum()), len(d), "every product in one cluster")
check((pr["share"] > 0.5).sum() >= 3, "at least three clusters are mostly one food group")
check(pr["fat"].max() > 50 and pr["sugars"].max() > 30, "an oily cluster and a sweet one")

# 13.4 to 13.6: a sample of 400 products
Zs = Z[np.random.default_rng(1).choice(len(Z), 400, replace=False)]
c = K.cophenetic_by_method(Zs)
check_eq(sorted(c), ["average", "complete", "single", "ward"], "four methods")
check(c["average"] == max(c.values()), "average linkage keeps the distances best")
check(abs(K.ward_two_ways(Zs, 5) - 1) < 1e-12, "scipy's and scikit-learn's Ward clusters are the same")
s = K.single_link_sizes(Zs, 5)
check(sum(s) == 400 and s[0] > 0.9 * 400, "single linkage: one giant cluster and a few stragglers")
report("test_clusters")
