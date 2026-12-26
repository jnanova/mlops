"""clusters.py (Lab 13): clustering. k-means and hierarchical clustering of nutrient profiles.

No labels now: the question is whether products fall into natural groups by their nutrients alone, and whether
those groups resemble the food groups that people use. Each product is a point of seven numbers, log(1 + value)
and then standardised, so that every nutrient counts and a few extreme products do not decide everything.

    FEATURES                       energy_kcal and six nutrients
    frames(p)                      (d, Z): the training products with all FEATURES, and their standardised
                                   log(1 + value) matrix (given)
    lloyd(Z, k, seed, iters)       (centres, labels, inertia): k-means by Lloyd's algorithm, written out
    k_scan(Z, ks)                  inertia and silhouette of KMeans for each k
    profile(d, labels)             the median grams of each cluster, and its most common food group
    cophenetic_by_method(Zs)       the cophenetic correlation of four kinds of linkage
    ward_two_ways(Zs, k)           the adjusted Rand index of scipy's Ward clusters and AgglomerativeClustering's
    single_link_sizes(Zs, k)       the cluster sizes when single linkage is cut into k clusters
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cophenet, fcluster, linkage
from scipy.spatial.distance import pdist
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

FEATURES = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]


def frames(p):
    """Given."""
    d = labdata.complete(labdata.split(p)[0], FEATURES)
    return d, StandardScaler().fit_transform(np.log1p(d[FEATURES]))


def lloyd(Z, k, seed=0, iters=100):
    """Start from k distinct rows of Z chosen by np.random.default_rng(seed).choice(len(Z), k, replace=False).
    Repeat: give each row the label of its nearest centre; move each centre to the mean of its rows; stop when no
    label changes (or after iters rounds). Return (centres, labels, inertia), inertia = the sum of squared
    distances of the rows to their centres."""
    # TODO 13.1: k-means by hand: assign, update, repeat
    raise NotImplementedError("TODO 13.1")


def k_scan(Z, ks):
    """A DataFrame, index ks (named "k"), columns "inertia" (KMeans(k, n_init=10, random_state=0).inertia_) and
    "silhouette" (silhouette_score of its labels with sample_size=2000, random_state=0)."""
    # TODO 13.2: Choosing k: the elbow and the silhouette
    raise NotImplementedError("TODO 13.2")


def profile(d, labels):
    """A DataFrame with one row per cluster label: the median of each of FEATURES in grams (from d, not Z), "n"
    (the number of products), and "top group" (the most common food_group among those that have one) with "share"
    (its share among them)."""
    # TODO 13.3: What each cluster is: medians in grams, and the food group it resembles
    raise NotImplementedError("TODO 13.3")


def cophenetic_by_method(Zs):
    """{method: cophenetic correlation} for the methods "single", "complete", "average", "ward": scipy's
    linkage(Zs, method), then cophenet(L, pdist(Zs))[0]."""
    # TODO 13.4: Four linkages, and how faithfully each tree keeps the distances
    raise NotImplementedError("TODO 13.4")


def ward_two_ways(Zs, k):
    """The adjusted Rand index between fcluster(linkage(Zs, "ward"), k, criterion="maxclust") and the labels of
    AgglomerativeClustering(n_clusters=k, linkage="ward") on Zs."""
    # TODO 13.5: Cutting the tree: scipy and scikit-learn agree
    raise NotImplementedError("TODO 13.5")


def single_link_sizes(Zs, k):
    """The sizes of the k clusters of single linkage (fcluster with maxclust), largest first, as a list."""
    # TODO 13.6: Single linkage chains
    raise NotImplementedError("TODO 13.6")
