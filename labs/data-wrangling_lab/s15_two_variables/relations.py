"""relations.py (Session 15): two variables at a time.

    pearson(x, y), spearman(x, y)    correlation coefficients, written from their definitions
    atwater(p)                       energy computed from fat, carbohydrates and protein (9, 4, 4 kcal per g)
    energy_scatter(p)                label energy against computed energy, with the line where they agree
    overplotting(p, x, y)            the same scatter three ways: opaque, transparent, hexagonal bins
    corr_heatmap(p, cols, method)    a heat map of the correlations of several columns
    pair_grid(p, cols, hue, n, seed) seaborn's pair plot of a sample of the products
"""
import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import seaborn as sns  # noqa: E402


def pearson(x, y):
    """Pearson's correlation of x and y (Series), over the rows where both are given: the covariance divided by
    the product of the standard deviations, computed with numpy from the definition."""
    # TODO 15.1: Pearson's r from its definition
    raise NotImplementedError("TODO 15.1")


def spearman(x, y):
    """Spearman's correlation: Pearson's correlation of the ranks (average ranks for ties) of x and y, over the
    rows where both are given."""
    # TODO 15.2: Spearman's rho: Pearson's r of the ranks
    raise NotImplementedError("TODO 15.2")


def atwater(p):
    """Energy in kcal per 100 g computed from fat, carbohydrates and protein: 9 fat + 4 carbohydrates + 4 protein."""
    return 9 * p["fat"] + 4 * p["carbohydrates"] + 4 * p["protein"]


def energy_scatter(p):
    """A Figure with one Axes: energy_kcal (y) against atwater(p) (x), points of size 4 with alpha 0.3, the line
    y = x from 0 to 900 in black, labels "computed from fat, carbohydrates, protein (kcal)" and "energy on the
    label (kcal)", equal scales (ax.set_aspect("equal"))."""
    # TODO 15.3: A scatter plot, and the line of agreement
    raise NotImplementedError("TODO 15.3")


def overplotting(p, x, y):
    """A Figure with three Axes side by side, sharing both axes: the scatter of y against x with opaque points
    (s=4), the same with alpha=0.05, and ax.hexbin with gridsize 40 and bins="log"; titled "opaque",
    "transparent", "hexagonal bins"."""
    # TODO 15.4: Too many points: transparency and hexagonal bins
    raise NotImplementedError("TODO 15.4")


def corr_heatmap(p, cols, method="spearman"):
    """(fig, corr): corr the correlation matrix of cols (DataFrame.corr with method); fig one Axes with a seaborn
    heat map of it, annotated with two decimals, the colour map "vlag" from -1 to 1, square cells."""
    # TODO 15.5: A heat map of correlations
    raise NotImplementedError("TODO 15.5")


def pair_grid(p, cols, hue, groups, n=1500, seed=1):
    """seaborn's pair plot (sns.pairplot) of cols for a random sample of n products (sample with random_state=seed)
    of the groups of hue in groups, coloured by hue in the order of groups, with small points (s=8, alpha 0.5);
    returns its Figure."""
    # TODO 15.6: Every pair at once: a pair plot
    raise NotImplementedError("TODO 15.6")
