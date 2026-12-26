"""review2.py (Session 24): a review of Units 3 to 5. Each function makes one chart that answers one question,
and every chart must pass the checklist of Session 23 (chart_lint) with no problems.

    grade_shares(p, groups)          the Nutri-Score grades of each food group, as shares
    grade_chart(shares)              100% bars, ordered, coloured in order, labelled directly
    serving_chart(p, subgroups)      sugars per serving, with intervals
    growth_chart(p, groups, last)    products added each year as an index, the last (partial) year marked
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s22_misleading"),
                os.path.join(HERE, "..", "s23_uncertainty")]
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import misleading  # noqa: E402
import uncertainty  # noqa: E402

GRADES = ["a", "b", "c", "d", "e"]
# an ordered (sequential) scheme for an ordered variable: dark green for a, dark red for e (ColorBrewer RdYlGn)
GRADE_COLOURS = ["#1A9850", "#91CF60", "#FEE08B", "#FC8D59", "#D73027"]


def grade_shares(p, groups):
    """A DataFrame with one row per food group of groups (in that order) and one column per grade a to e: the share
    of the group's products with a known grade that have that grade (each row adds up to 1); a column "n" last,
    the number of products with a known grade."""
    # TODO 24.1: Shares of an ordered variable
    raise NotImplementedError("TODO 24.1")


def grade_chart(shares, title):
    """A Figure with one Axes: horizontal 100% stacked bars of shares (one bar per row, the first row at the top;
    grades a to e left to right in GRADE_COLOURS), each segment of 8% or more labelled inside with its grade
    letter; y tick labels "group (n = N)"; x label "share of products", y label "food group"; x axis from 0 to 1; no
    legend; the title title."""
    # TODO 24.2: A 100% bar chart that needs no legend
    raise NotImplementedError("TODO 24.2")


def serving_chart(p, subgroups, title, b=1000):
    """A Figure from uncertainty.interval_plot: the median sugars per serving (misleading.per_serving) of each
    subgroup of subgroups, with its 95% bootstrap interval (b resamples, seed 0, at least 20 values); x label
    "sugars per serving (g), median and 95% interval"; y label "subgroup"; the title title."""
    # TODO 24.3: Per serving, with intervals
    raise NotImplementedError("TODO 24.3")


def growth_chart(p, groups, first, last, base, title):
    """A Figure from misleading.indexed_chart: the products of each food group of groups added in each year from
    first to last (the year of created), as an index with base = 100, with the last year's points drawn hollow
    (a second plot of the last point only, white face) and the note "last year: to <date>" (the date of the
    latest product, "%d %b %Y") at the top left of the Axes; x label "year"; the title title."""
    # TODO 24.4: Growth, honestly
    raise NotImplementedError("TODO 24.4")
