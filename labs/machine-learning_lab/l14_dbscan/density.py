"""density.py (Lab 14): density-based clustering. DBSCAN, the k-distance plot, noise as a signal, HDBSCAN.

k-means looks for round clusters around centres and puts every point in one. DBSCAN looks for dense regions of any
shape, joined through their core points, and leaves the points in thin regions as noise. Two half-moons first,
where the answer is known; then the nutrient profiles of Lab 13, where the noise turns out to be worth reading.

    moons_ari(eps)                    adjusted Rand index against the truth of k-means (k = 2) and of DBSCAN
    k_distance(Z, k)                  the distance of every point to its k-th nearest other point, sorted
    core_by_hand(Z, eps, min_samples) a boolean array: which points are core points
    eps_scan(Z, eps_list, min_samples)  clusters found and share of noise, for each eps
    noise_and_labels(d, labels)       share of products whose label energy disagrees with 9/4/4, in noise and not
    hdbscan_labels(Z, min_cluster_size)  the labels of HDBSCAN
    agreement_with_groups(d, labels)  adjusted Rand index of a clustering with the food groups
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, HDBSCAN, KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.neighbors import NearestNeighbors

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import mlhelp  # noqa: E402


def moons_ari(eps=0.15, min_samples=5):
    """On mlhelp.moons(400): {"k-means": ARI of KMeans(2, n_init=10, random_state=0), "DBSCAN": ARI of
    DBSCAN(eps=eps, min_samples=min_samples)}, each against the true moon of every point."""
    # TODO 14.1: Two half-moons: centres fail, density succeeds
    raise NotImplementedError("TODO 14.1")


def k_distance(Z, k):
    """NearestNeighbors(n_neighbors=k + 1) on Z; the distance in column k of kneighbors (column 0 is the point
    itself), sorted from small to large."""
    # TODO 14.2: The k-distance plot, for choosing eps
    raise NotImplementedError("TODO 14.2")


def core_by_hand(Z, eps, min_samples):
    """A point is a core point if at least min_samples points (itself included) lie within distance eps of it. Use
    NearestNeighbors(radius=eps).radius_neighbors(Z, return_distance=False) and count."""
    # TODO 14.3: Core points, counted
    raise NotImplementedError("TODO 14.3")


def eps_scan(Z, eps_list, min_samples=10):
    """A DataFrame, index eps_list (named "eps"), columns "clusters" (labels other than -1) and "noise" (share of
    points labelled -1) of DBSCAN(eps, min_samples=min_samples)."""
    # TODO 14.4: How eps changes the answer
    raise NotImplementedError("TODO 14.4")


def energy_disagrees(d):
    """Given: True where energy_kcal differs from 9 fat + 4 carbohydrates + 4 protein by more than 50 kcal."""
    return ((d["energy_kcal"] - (9 * d["fat"] + 4 * d["carbohydrates"] + 4 * d["protein"])).abs() > 50).to_numpy()


def noise_and_labels(d, labels):
    """{"noise": share of energy_disagrees among the points labelled -1, "clustered": the same among the others}."""
    # TODO 14.5: Noise as a signal: odd products, odd labels
    raise NotImplementedError("TODO 14.5")


def hdbscan_labels(Z, min_cluster_size=50):
    """HDBSCAN(min_cluster_size=min_cluster_size, copy=True).fit_predict(Z): no eps to choose."""
    # TODO 14.6: HDBSCAN: densities of every level
    raise NotImplementedError("TODO 14.6")


def agreement_with_groups(d, labels):
    """The adjusted Rand index between the labels and food_group, over the products whose food group is known."""
    # TODO 14.7: Do the clusters match the food groups?
    raise NotImplementedError("TODO 14.7")
