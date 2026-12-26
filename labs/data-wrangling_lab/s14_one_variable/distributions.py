"""distributions.py (Session 14): one variable at a time. Numbers that describe a distribution, and the plots
that show it.

    fd_width(x), fd_bins(x)     the Freedman-Diaconis bin width, and the number of bins it gives
    ecdf(x)                     the empirical cumulative distribution: sorted values and their proportions
    silverman(x), kde(x, grid, bw)   a bandwidth, and a Gaussian kernel density estimate written with numpy
    robust_summary(x)           mean and median, standard deviation, IQR and MAD, skewness
    bins_compared(x, label)     three histograms of the same data: too few bins, Freedman-Diaconis, too many
    ecdf_by_group(p, col, groups)   one ECDF per group on one Axes
    box_and_violin(p, col, by, groups)   the same groups as box plots and as violins
"""
import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import seaborn as sns  # noqa: E402


def fd_width(x):
    """The Freedman-Diaconis bin width of the values of x that are not missing: 2 IQR / n ** (1/3)."""
    # TODO 14.1: A bin width from the data
    raise NotImplementedError("TODO 14.1")


def fd_bins(x):
    """The number of bins of width fd_width(x) that cover the values, from the smallest to the largest (at least
    1): ceil((max - min) / width)."""
    v = pd.Series(x).dropna()
    return max(1, int(np.ceil((v.max() - v.min()) / fd_width(v))))


def ecdf(x):
    """(values, proportions): the values of x that are not missing, sorted, and for the i-th of them (counting
    from 1) the proportion i / n of values at or below it; two numpy arrays."""
    # TODO 14.2: The empirical cumulative distribution
    raise NotImplementedError("TODO 14.2")


def silverman(x):
    """Silverman's rule of thumb for the bandwidth: 0.9 min(sd, IQR / 1.34) n ** (-1/5)."""
    v = pd.Series(x).dropna()
    iqr = v.quantile(0.75) - v.quantile(0.25)
    return 0.9 * min(v.std(), iqr / 1.34) * len(v) ** (-0.2)


def kde(x, grid, bw):
    """The Gaussian kernel density estimate of the values of x (missing ones dropped) at the points of grid, with
    bandwidth bw: the mean over the values v of exp(-((t - v) / bw) ** 2 / 2) / (bw sqrt(2 pi)). Computed with
    numpy broadcasting (a grid x values array), without a Python loop."""
    # TODO 14.3: A kernel density estimate with numpy
    raise NotImplementedError("TODO 14.3")


def robust_summary(x):
    """A Series with n, mean, median, sd, iqr, mad (the median of the absolute differences from the median) and
    skew (pandas' sample skewness) of the values of x that are not missing."""
    # TODO 14.4: Numbers that describe a distribution
    raise NotImplementedError("TODO 14.4")


def bins_compared(x, label):
    """A Figure with three Axes side by side (y axes not shared): histograms of x with 5 bins, with fd_bins(x) bins
    and with 300 bins; each titled with its number of bins ("5 bins", ...); x label label on each."""
    # TODO 14.5: Three choices of bins
    raise NotImplementedError("TODO 14.5")


def ecdf_by_group(p, col, groups):
    """A Figure with one Axes: for each food group of groups, the ECDF of col in that group as a step line
    (ax.step with where="post") labelled with the group's name; a legend; y label "proportion of products"."""
    # TODO 14.6: ECDFs of several groups on one Axes
    raise NotImplementedError("TODO 14.6")


def box_and_violin(p, col, by, groups):
    """A Figure with two Axes side by side, sharing the y axis: seaborn box plots (left) and violin plots (right,
    cut=0) of col for each value of by in groups, in that order (order=groups)."""
    # TODO 14.7: Box plots and violins
    raise NotImplementedError("TODO 14.7")
