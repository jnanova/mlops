"""cats.py (Lab 11): histogram gradient boosting, LightGBM and CatBoost. Saturated fat, now with the brand and the
food subgroup of each product.

Exact split finding sorts every feature at every node. Histogram methods (LightGBM, XGBoost's "hist", scikit-learn's
HistGradientBoosting) first cut each feature into at most a few hundred bins, and then only add up gradients per
bin. LightGBM also grows each tree leaf by leaf, always splitting the leaf with the largest gain. Categorical
features with many values (1,370 brands) need care: replacing a brand by the mean target of its products leaks
each product's own answer into its feature. CatBoost's ordered target statistics avoid that.

    NUMERIC                        the seven nutrients of Lab 10
    frames(p)                      (A, ya, V, yv): DataFrames with NUMERIC, "brand" and "group" (given)
    quantile_bins(x, max_bin)      the bin edges at the quantiles of x, and the bin of every value
    histogram_split(codes, g, h, lam)   the best split between bins, from sums of g and h per bin
    speed_table(A, ya, V, yv)      exact against histogram boosting: validation R squared and seconds
    leaves_table(A, ya, V, yv)     LightGBM with num_leaves 4, 8, 31, 127, 511
    naive_target_mean(cat, y)      each category replaced by the mean y of its rows (the row's own y included)
    ordered_statistic(cat, y, prior, seed)  each row by the mean y of the rows before it in a random order
    category_table(A, ya, V, yv)   five ways of using the categories: training and validation R squared
"""
import os
import sys
import time

import catboost as cb
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

NUMERIC = ["fat", "carbohydrates", "sugars", "protein", "salt", "energy_kcal", "fibre"]


def frames(p):
    """Given: the products of Lab 10 (the same split), as DataFrames with NUMERIC (fibre may be missing), "brand"
    (brand_key, "(none)" where missing) and "group" (food_subgroup, "(none)" where missing), both as text."""
    d = labdata.complete(labdata.split(p)[0], NUMERIC[:6] + ["saturated_fat"])
    d = d.assign(brand=d["brand_key"].fillna("(none)").astype(str),
                 group=d["food_subgroup"].astype(object).fillna("(none)").astype(str))
    A, V = train_test_split(d, test_size=0.25, random_state=0)
    cols = NUMERIC + ["brand", "group"]
    return A[cols], A["saturated_fat"].to_numpy(), V[cols], V["saturated_fat"].to_numpy()


def quantile_bins(x, max_bin=255):
    """edges = the distinct values of np.quantile(x, the max_bin - 1 levels k / max_bin, k = 1 ... max_bin - 1);
    codes = np.searchsorted(edges, x, side="left"), so that bin b holds the values in (edges[b-1], edges[b]]. Return
    (edges, codes)."""
    # TODO 11.1: Cutting a feature into bins at its quantiles
    raise NotImplementedError("TODO 11.1")


def histogram_split(codes, g, h, lam=1.0):
    """The sums of g and of h in every bin (np.bincount with weights), then running sums over the bins: a split
    after bin b sends bins 0 ... b left. Return (b, gain) of the largest gain, the gain of Lab 10 (with the 1/2,
    gamma 0), over the splits that leave at least one row on each side."""
    # TODO 11.2: Split finding on a histogram: one pass over the bins
    raise NotImplementedError("TODO 11.2")


def speed_table(A, ya, V, yv):
    """A DataFrame, index "GradientBoostingRegressor (exact)", "HistGradientBoostingRegressor", "LGBMRegressor",
    columns "R2" and "seconds", for 400 trees at learning rate 0.05 on the NUMERIC columns: the first with
    max_depth=4 and fibre left out (it does not take missing values), random_state=0; the second with
    random_state=0; the third with verbose=-1, random_state=0."""
    # TODO 11.3: Exact against histogram: the same quality, a fraction of the time
    raise NotImplementedError("TODO 11.3")


def leaves_table(A, ya, V, yv, sizes=(4, 8, 31, 127, 511)):
    """A Series, index sizes (named "num_leaves"), of validation R squared of LGBMRegressor(n_estimators=400,
    learning_rate=0.05, num_leaves=n, verbose=-1, random_state=0) on NUMERIC."""
    # TODO 11.4: Leaf-wise trees: num_leaves, not depth
    raise NotImplementedError("TODO 11.4")


def naive_target_mean(cat, y):
    """An array: for each row, the mean of y over all the rows of its category (its own row included)."""
    # TODO 11.5: The naive target mean, and why it leaks
    raise NotImplementedError("TODO 11.5")


def ordered_statistic(cat, y, prior, seed=0):
    """CatBoost's ordered target statistic: put the rows in a random order (np.random.default_rng(seed).permutation);
    walking along it, give each row (sum of y of the earlier rows of its category + prior) / (number of those rows
    + 1), then add its own y to its category's sums. A row never sees its own y. Return the array in the original
    row order."""
    # TODO 11.6: Ordered target statistics: only the past may speak
    raise NotImplementedError("TODO 11.6")


def category_table(A, ya, V, yv):
    """A DataFrame, index the five models below, columns "train_R2" and "R2" (validation). All LightGBM models are
    LGBMRegressor(n_estimators=400, learning_rate=0.05, verbose=-1, random_state=0); prior = the mean of ya.
      "no categories":               NUMERIC only
      "group as a category":         NUMERIC and group as a pandas category (the validation part with the same
                                     categories as the training part)
      "brand, naive target mean":    NUMERIC and the naive target mean of brand; on the validation part, the mean
                                     of ya by brand, prior for unseen brands
      "brand, ordered statistic":    the same, with ordered_statistic on the training part; on the validation part,
                                     (sum of ya + prior) / (count + 1) by brand, prior for unseen brands
      "CatBoost, brand and group":   CatBoostRegressor(iterations=1000, learning_rate=0.05, depth=6, verbose=0,
                                     random_seed=0, cat_features=["brand", "group"]) on all the columns"""
    # TODO 11.7: Five ways to use the categories
    raise NotImplementedError("TODO 11.7")
