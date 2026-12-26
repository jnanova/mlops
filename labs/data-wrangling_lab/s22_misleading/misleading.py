"""misleading.py (Session 22): how charts mislead, measured. Every chart here is true to the numbers it shows; the
question is what a reader takes away.

    lie_factor(v1, v2, baseline)      Tufte's lie factor of bars that start at baseline
    bars_two_ways(values, baseline)   the same bars from zero and from a cut axis
    per_serving(p, col)               a nutrient per serving instead of per 100 g (or 100 ml)
    rank_change(p, col, min_n)        how the ranking of the subgroups changes with the basis
    dual_axis(df, left, right, ...)   two series on two y axes (given: the chart to avoid)
    index_to(df, base)                each column as 100 at the base row
    indexed_chart(df, base)           the honest chart of two series of different units
    funnel_limits(p0, n, z)           where a share of n products lies by chance alone
    funnel_plot(table, p0)            shares against their bases, with the limits
    window_changes(s, lag)            the change over every window of lag steps
    bubble_sizes(values, biggest, by) marker areas that are proportional to the values, or (wrongly) the radii
"""
import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE, GREY = "#0072B2", "#E69F00", "#999999"


def lie_factor(v1, v2, baseline=0.0):
    """Tufte's lie factor of two bars of the values v1 and v2 drawn from baseline: the change the reader sees,
    (v2 - baseline) / (v1 - baseline) - 1, divided by the change in the data, v2 / v1 - 1."""
    # TODO 22.1: The lie factor
    raise NotImplementedError("TODO 22.1")


def bars_two_ways(values, baseline, label):
    """A Figure with two Axes side by side, both with vertical bars of values (a Series; labels from its index)
    and the y label label: on the left the bars start at 0; on the right the y axis starts at baseline
    (set_ylim(baseline, ...)). Each Axes has the title "lie factor %.1f" for its own baseline (from the first two
    values)."""
    # TODO 22.2: The same bars, from zero and from a cut axis
    raise NotImplementedError("TODO 22.2")


def per_serving(p, col):
    """col per serving: col (which is per 100 g, or per 100 ml for liquids) times serving_value / 100, for the
    products whose serving size is known in g or ml and is more than 0; missing for the others."""
    # TODO 22.3: Per serving, not per 100 g
    raise NotImplementedError("TODO 22.3")


def rank_change(p, col, min_n=30):
    """For each food_subgroup with at least min_n products whose col per 100 g and per serving are both known: the
    median per 100 g ("per_100g"), the median per serving ("per_serving"), the median serving size
    ("serving"), the number of products ("n"), and the ranks of the two medians ("rank_100g", "rank_serving";
    1 = the largest; ties take the order of the rows, method "first"). Sorted by per_100g, largest first."""
    # TODO 22.4: Two rankings of the same products
    raise NotImplementedError("TODO 22.4")


def dual_axis(df, left, right, right_lim=None):
    """(Given.) The chart to avoid: df[left] on the left y axis and df[right] on a second y axis (twinx), whose
    range the author chooses (right_lim). The crossing and the "trend" are the author's choice, not the data's."""
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.plot(df.index, df[left], color=BLUE, marker="o")
    ax.set_ylabel(left, color=BLUE)
    ax2 = ax.twinx()
    ax2.plot(df.index, df[right], color=ORANGE, marker="s")
    ax2.set_ylabel(right, color=ORANGE)
    ax2.spines["right"].set_visible(True)
    if right_lim is not None:
        ax2.set_ylim(*right_lim)
    ax2.grid(False)
    return fig


def index_to(df, base):
    """df with each column divided by its value in the row base and multiplied by 100: every series starts (or
    passes) at 100 at base, so that series of different units share one axis."""
    # TODO 22.5: An index: 100 at the base
    raise NotImplementedError("TODO 22.5")


def indexed_chart(df, base):
    """A Figure with one Axes: each column of index_to(df, base) as a line with markers, coloured BLUE, ORANGE, ...
    in column order and labelled at its last point with the column name (ax.text, no legend); a grey dashed
    horizontal line at 100; the y label "index (%s = 100)" % base."""
    # TODO 22.6: Both series on one honest axis
    raise NotImplementedError("TODO 22.6")


def funnel_limits(p0, n, z=1.96):
    """The limits p0 -/+ z sqrt(p0 (1 - p0) / n) of a share of n products when every product is like the whole
    (share p0), clipped to [0, 1]: two arrays (lower, upper), one value for each n."""
    # TODO 22.7: Where a share lies by chance
    raise NotImplementedError("TODO 22.7")


def funnel_plot(table, p0, label):
    """A Figure with one Axes: table["share"] against table["n"] as points (grey, alpha 0.6), the x axis on a log
    scale; the funnel_limits for n from 1 to the largest n as two lines (BLUE) and p0 as a dashed line; x label
    "products of the brand (log scale)", y label label. Returns (fig, outside), where outside is the number of
    rows of table outside the limits."""
    # TODO 22.8: A funnel plot
    raise NotImplementedError("TODO 22.8")


def window_changes(s, lag):
    """The relative change s[t] / s[t - lag] - 1 for every t that has a value lag steps before it (the first lag
    values are dropped)."""
    # TODO 22.9: Every window, not the chosen one
    raise NotImplementedError("TODO 22.9")


def bubble_sizes(values, biggest=2000.0, by="area"):
    """Marker sizes for plt.scatter (its s is an area, in points squared) for values (an array), the largest
    value getting biggest: proportional to the values when by is "area" (right); proportional to the squares of
    the values when by is "radius" (the radius proportional to the value, which is wrong)."""
    # TODO 22.10: Bubbles: scale the area, not the radius
    raise NotImplementedError("TODO 22.10")
