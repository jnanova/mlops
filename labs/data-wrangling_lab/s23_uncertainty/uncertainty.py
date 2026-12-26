"""uncertainty.py (Session 23): how sure is a number, and can a comparison turn round? Then a checklist that a
program can apply to a chart.

    bootstrap_medians(x, b, seed)     the medians of b resamples of x
    percentile_interval(boot, level)  the middle level of the bootstrap medians
    interval_table(p, col, by, ...)   a median and its interval for each group
    interval_plot(table, label)       dots and intervals, sorted
    difference_interval(x, y, ...)    the interval of the difference of two medians
    simpson_table(p, col, a, b, by)   the medians of two kinds overall and within each group
    mix_table(p, by, kind, levels)    how the groups make up each kind
    simpson_plot(table, a, b, label)  the paradox in one chart
    chart_lint(fig)                   the problems a program can find in a chart
"""
import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.container import BarContainer  # noqa: E402

BLUE, ORANGE, GREY = "#0072B2", "#E69F00", "#999999"


def bootstrap_medians(x, b=2000, seed=0):
    """An array of b medians: each the median of len(x) values drawn from x with replacement, with the generator
    np.random.default_rng(seed) and one call rng.integers(0, n, size=(b, n)) for all the draws. Missing values of
    x are dropped first."""
    # TODO 23.1: The bootstrap
    raise NotImplementedError("TODO 23.1")


def percentile_interval(boot, level=0.95):
    """The percentile interval: the (1 - level)/2 and (1 + level)/2 quantiles of boot, as a pair of floats."""
    # TODO 23.2: A percentile interval
    raise NotImplementedError("TODO 23.2")


def interval_table(p, col, by, min_n=20, b=2000, seed=0):
    """For each group of by with at least min_n known values of col: "n", "median", and the 95% percentile interval
    of the median ("lo", "hi") from bootstrap_medians(values, b, seed). Sorted by median, largest first."""
    # TODO 23.3: An interval for every group
    raise NotImplementedError("TODO 23.3")


def interval_plot(table, label):
    """A Figure with one Axes: one row per row of table, the largest median at the top: a horizontal line from lo
    to hi (ax.hlines, BLUE) and a dot at the median (BLUE); the y tick labels "name (n = N)"; x label label."""
    # TODO 23.4: Show the interval, not only the dot
    raise NotImplementedError("TODO 23.4")


def difference_interval(x, y, b=2000, seed=0, level=0.95):
    """The median of y minus the median of x, and the percentile interval of that difference from b bootstrap
    medians of each (bootstrap_medians(x, b, seed) and bootstrap_medians(y, b, seed + 1)): (diff, lo, hi)."""
    # TODO 23.5: The interval of a difference
    raise NotImplementedError("TODO 23.5")


def simpson_table(p, col, a, b, by, kind="nova_group"):
    """The median of col for the products whose kind is a and for those whose kind is b ("median_a", "median_b"),
    their counts ("n_a", "n_b") and "b_higher" (median_b > median_a): one row for each group of by in which both
    kinds have at least one product, sorted by by, and a last row "all" for all the products of the two kinds
    that have a group."""
    # TODO 23.6: Overall and within each group
    raise NotImplementedError("TODO 23.6")


def mix_table(p, by, kind, levels):
    """The share of each group of by among the products of each level of kind (levels a list): a DataFrame with a
    column per level whose values add up to 1, products with by or kind missing left out."""
    # TODO 23.7: Why: the mix of groups
    raise NotImplementedError("TODO 23.7")


def simpson_plot(table, a, b, label):
    """A Figure with one Axes: for each row of table, the median_a (GREY dot) and median_b (ORANGE dot) on one
    horizontal line joined by a thin grey segment, the row "all" at the top and drawn in bold; a legend with the
    two kinds ("NOVA a", "NOVA b"); x label label."""
    # TODO 23.8: The paradox in one chart
    raise NotImplementedError("TODO 23.8")


def chart_lint(fig):
    """A list of the problems found in fig, as strings, in this order for each Axes ax (numbered from 1):
    "axes N: no x label" and "axes N: no y label" (only when the axis is visible and has tick labels),
    "axes N: bars do not start at 0" (a bar chart whose value axis does not include 0), "axes N: a second y axis"
    (another Axes of fig at the same position); then, for the figure, "no title" if neither fig nor any Axes has a
    title, and "pie with more than 5 slices" for each such pie."""
    # TODO 23.9: A checklist that a program can apply
    raise NotImplementedError("TODO 23.9")
