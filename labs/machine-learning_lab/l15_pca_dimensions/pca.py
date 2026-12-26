"""pca.py (Lab 15): principal components, maps in two dimensions, and the curse of dimensionality, measured.

Seven numbers per product are already more than the eye can see at once. PCA finds the directions along which the
products vary most, so that two or three of them can show most of the variation. t-SNE and UMAP draw a map instead:
they try to keep the neighbours of every product near it. Then the opposite question: what goes wrong when the number
of features grows, and why distances, and the methods built on them, suffer.

    FEATURES                         energy_kcal and six nutrients
    frames(p)                        (d, Z) as in Lab 13: standardised log(1 + value) (given)
    pca_by_svd(Z)                    (components, explained variance ratio) from the SVD of the centred matrix
    components_for(Z, share)         how many components explain at least that share of the variance
    loadings(Z, k)                   the first k components as a table (rows PC1.., columns FEATURES)
    reconstruction_mse(Z, ks)        mean squared error of Z rebuilt from k components, for each k
    knn_after_pca(X, y, ks)          5-fold accuracy of scale -> PCA(k) -> k-NN, for each k
    sample(Z, n, seed)               the row numbers of n products chosen at random, in order (given)
    neighbours_kept(H, L, k)         the share of the k nearest neighbours in H that are still neighbours in the map L
    tsne_maps(Z, perplexities, seed) one t-SNE map in the plane for each perplexity
    umap_map(Z, n_neighbors, seed)   one UMAP map in the plane, if the package umap-learn is installed (given)
    distance_contrast(ds, n, seed)   (farthest - nearest) / nearest distance from a random point, in d dimensions
    knn_with_noise(X, y, extras)     5-fold accuracy of a scaled k-NN when useless random columns are added (given)
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier, NearestNeighbors
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
import mlhelp  # noqa: E402

FEATURES = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]
CV = StratifiedKFold(5, shuffle=True, random_state=0)


def frames(p):
    """Given."""
    d = labdata.complete(labdata.split(p)[0], FEATURES)
    return d, StandardScaler().fit_transform(np.log1p(d[FEATURES]))


def pca_by_svd(Z):
    """Centre Z; np.linalg.svd(Zc, full_matrices=False) = U S Vt. The components are the rows of Vt; the variance
    along each is S^2 / (n - 1); return (Vt, the variances divided by their sum)."""
    # TODO 15.1: PCA from the singular value decomposition
    raise NotImplementedError("TODO 15.1")


def components_for(Z, share=0.9):
    """The smallest k such that the first k explained variance ratios of PCA().fit(Z) sum to at least share."""
    # TODO 15.2: How many components? The scree and the cumulative share
    raise NotImplementedError("TODO 15.2")


def loadings(Z, k=3):
    """A DataFrame, index "PC1" ... "PCk", columns FEATURES: PCA(k).fit(Z).components_, each row's sign turned so
    that its largest entry in absolute value is positive (the sign of a component is arbitrary)."""
    # TODO 15.3: Reading the components: loadings
    raise NotImplementedError("TODO 15.3")


def reconstruction_mse(Z, ks):
    """A Series, index ks (named "k"): mean of (Z - PCA(k).inverse_transform(PCA(k).transform(Z)))^2, with one PCA
    fitted per k."""
    # TODO 15.4: Compress and rebuild: what k components keep
    raise NotImplementedError("TODO 15.4")


def knn_after_pca(X, y, ks):
    """A Series, index ks: mean cross_val_score (cv=CV) of make_pipeline(StandardScaler(), PCA(k),
    KNeighborsClassifier(5)). PCA inside the pipeline, so that it is fitted on the training folds only."""
    # TODO 15.5: PCA as a step of a pipeline
    raise NotImplementedError("TODO 15.5")


def sample(Z, n=1500, seed=0):
    """Given. The row numbers of n rows of Z, chosen at random without repetition and put in order: enough products
    for a map, and few enough to draw one in a few seconds."""
    return np.sort(np.random.default_rng(seed).choice(len(Z), n, replace=False))


def neighbours_kept(H, L, k=10):
    """For every row, take its k nearest neighbours in H and its k nearest neighbours in the map L (the row itself
    left out of both): which share of the first list is also in the second? Return the mean share over all rows."""
    # TODO 15.6: How many neighbours does a map keep?
    raise NotImplementedError("TODO 15.6")


def tsne_maps(Z, perplexities, seed=0):
    """A dictionary {perplexity: map}: the map is TSNE(perplexity=..., random_state=seed).fit_transform(Z), one row
    of two coordinates for every row of Z."""
    # TODO 15.7: One t-SNE map for each perplexity
    raise NotImplementedError("TODO 15.7")


def umap_map(Z, n_neighbors=15, min_dist=0.1, seed=0):
    """Given. A map of Z in the plane by UMAP, or None if the package umap-learn is not installed."""
    try:
        import umap
    except ImportError:
        print("UMAP is missing; install it with: python3 -m pip install umap-learn==0.6.1")
        return None
    # one job, because a fixed seed allows only one; the layout method of versions up to 0.6 (newer ones ask for it)
    more = {"compatibility_layout": True} if "compatibility_layout" in umap.UMAP().get_params() else {}
    return umap.UMAP(n_neighbors=n_neighbors, min_dist=min_dist, random_state=seed, n_jobs=1, **more).fit_transform(Z)


def distance_contrast(ds, n=1000, seed=0):
    """A Series, index ds (named "d"): for P = mlhelp.cube(n, d, seed) and the query q = mlhelp.cube(1, d,
    seed + 1)[0], the distances from q to every row of P, and (max - min) / min of them."""
    # TODO 15.8: The curse of dimensionality: distances lose their contrast
    raise NotImplementedError("TODO 15.8")


def knn_with_noise(X, y, extras, seed=0):
    """Given. A Series, index extras: mean cross_val_score (cv=CV) of make_pipeline(StandardScaler(),
    KNeighborsClassifier(5)) on X with e extra columns of mlhelp.cube(len(X), e, seed) beside it (none for e = 0)."""
    X = np.asarray(X, dtype=float)
    out = {}
    for e in extras:
        Xe = np.column_stack([X, mlhelp.cube(len(X), e, seed)]) if e else X
        out[e] = float(cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(5)), Xe, y, cv=CV).mean())
    return pd.Series(out, name="accuracy").rename_axis("extra columns")
