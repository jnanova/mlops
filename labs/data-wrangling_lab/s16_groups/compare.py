"""compare.py (Session 16): comparing groups.

    group_stats(p, col, by, min_n)     n, quartiles and median of col for each group with at least min_n values
    dot_interval(stats, label)         a dot plot: the median of each group, and a bar for its middle half
    small_multiples(p, col, by, groups, bins)   one histogram per group, in a column of Axes with one x scale
    stacked_shares(table, colours)     100% stacked bars of a table of shares
    jitter_strip(p, col, by, groups, seed)      every product as a point, spread sideways at random
"""
import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def group_stats(p, col, by, min_n=30):
    """A DataFrame indexed by the groups of by that have at least min_n values of col: n, q1, median, q3; sorted by
    median, smallest first."""
    # TODO 16.1: The numbers behind the dots
    raise NotImplementedError("TODO 16.1")


def dot_interval(stats, label):
    """A Figure with one Axes: for each row of stats (bottom to top in its order), a horizontal line from q1 to
    q3 (ax.hlines, lw 3) and a dot at the median (ax.scatter); the y tick labels "group (n)"; x label label."""
    # TODO 16.2: A dot plot with intervals
    raise NotImplementedError("TODO 16.2")


def small_multiples(p, col, by, groups, bins):
    """A Figure with one Axes per group (a single column, sharex=True): the histogram of col in that group with
    the given bins, the group's name written inside the Axes at its top left (ax.text with transform=ax.transAxes),
    and a common x label col on the bottom Axes."""
    # TODO 16.3: Small multiples
    raise NotImplementedError("TODO 16.3")


def stacked_shares(table, colours):
    """A Figure with one Axes: horizontal bars, one per row of table (a DataFrame of shares, rows summing to 1),
    each made of segments for its columns in order, left to right (ax.barh with left=), in the colours of
    colours; x from 0 to 1; a legend with the column names."""
    # TODO 16.4: Shares as stacked bars
    raise NotImplementedError("TODO 16.4")


def jitter_strip(p, col, by, groups, seed=0):
    """A Figure with one Axes: for group i of groups, every value of col in that group as a point at x = i plus
    a random shift, uniform in [-0.25, 0.25] (numpy's default_rng(seed)), with alpha 0.4; x ticks the group
    names; and a short black line at each group's median."""
    # TODO 16.5: Every product as a point
    raise NotImplementedError("TODO 16.5")
