"""Tests of density.py (Lab 14). Run: make test (or python3 test_density.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "l13_clustering"))
import numpy as np  # noqa: E402
from sklearn.cluster import DBSCAN, KMeans  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import clusters  # noqa: E402
import density as D  # noqa: E402

# 14.1
m = D.moons_ari(0.15)
check(m["DBSCAN"] > 0.95 and m["k-means"] < 0.4, "DBSCAN finds the two moons; k-means cuts them across")
check(D.moons_ari(0.25)["DBSCAN"] < 0.1, "too large an eps joins the moons into one")

d, Z = clusters.frames(labdata.load_release())

# 14.2
kd = D.k_distance(Z, 9)
check_eq(len(kd), len(Z), "one distance per product")
check(np.all(np.diff(kd) >= 0), "sorted")
check(0.3 < np.median(kd) < 0.7 and kd[-1] > 3, "most products have close neighbours; a few are far from all")

# 14.3
db = DBSCAN(eps=0.7, min_samples=10).fit(Z)
mine = D.core_by_hand(Z, 0.7, 10)
check(np.array_equal(np.flatnonzero(mine), np.sort(db.core_sample_indices_)), "the same core points as DBSCAN")

# 14.4
t = D.eps_scan(Z, [0.3, 0.5, 0.7, 1.0])
check_eq(list(t.columns), ["clusters", "noise"], "the columns")
check(t["noise"].is_monotonic_decreasing, "a larger eps: less noise")
check(t["clusters"].iloc[0] > t["clusters"].iloc[-1], "and fewer, larger clusters")

# 14.5
lab = DBSCAN(eps=1.0, min_samples=10).fit_predict(Z)
s = D.noise_and_labels(d, lab)
check(s["noise"] > 5 * s["clustered"], "products whose energy disagrees with the label are far more often noise")

# 14.6
h = D.hdbscan_labels(Z, 50)
check_eq(len(h), len(Z), "one label per product")
check(h.max() >= 1 and 0.01 < np.mean(h == -1) < 0.5, "some clusters, and some noise")

# 14.7
km = KMeans(6, n_init=10, random_state=0).fit_predict(Z)
a_km, a_db = D.agreement_with_groups(d, km), D.agreement_with_groups(d, lab)
check(0.05 < a_km < 0.6, "k-means clusters resemble the food groups, loosely")
check(a_db < a_km, "DBSCAN with one large cluster matches them less")
report("test_density")
