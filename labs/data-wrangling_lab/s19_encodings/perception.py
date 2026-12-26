"""perception.py (Session 19): choosing how to show a number. Position on a common scale is read best; angles and
areas worst (Cleveland and McGill, 1984).

    pie_and_bar(shares)         the same shares as a pie and as sorted bars
    dot_chart(values, label)    a Cleveland dot chart: one dot per category, sorted
    bank_aspect(x, y)           the aspect ratio that banks the slopes of a line to 45 degrees
    banked_pair(x, y, label)    a line chart at the usual shape and banked
    slope_chart(table, left, right)   how each row changes between two columns
    bad_chart(p), better_chart(p)     a chart that hides its message (given), and one that tells it
"""
import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def pie_and_bar(shares):
    """A Figure with two Axes side by side: a pie of shares (a Series, labels from its index), and horizontal bars
    of the same shares sorted so that the largest is at the top, with each value written at the end of its bar
    as a percentage ("%.0f%%")."""
    # TODO 19.1: The same numbers as angles and as lengths
    raise NotImplementedError("TODO 19.1")


def dot_chart(values, label):
    """A Figure with one Axes: values (a Series) as dots, one row per category, sorted so that the largest is at
    the top, with light horizontal guide lines (ax.hlines from the left edge 0 to the dot), x label label."""
    # TODO 19.2: A dot chart
    raise NotImplementedError("TODO 19.2")


def bank_aspect(x, y):
    """Cleveland's banking to 45 degrees by the median absolute slope: with s the slopes dy/dx of the segments of
    the line through (x, y) (segments with dx = 0 skipped), Rx and Ry the ranges of x and y, the aspect ratio
    (height / width of the plotting area) Ry / (Rx median |s|), at which the median segment is drawn at 45
    degrees."""
    # TODO 19.3: The aspect ratio that banks a line to 45 degrees
    raise NotImplementedError("TODO 19.3")


def banked_pair(x, y, label):
    """A Figure with two Axes, one above the other: the line (x, y) with its box aspect 1 (a square), and the same
    line with its box aspect bank_aspect(x, y) (ax.set_box_aspect); titled "square" and "banked to 45 degrees"."""
    # TODO 19.4: Square, and banked
    raise NotImplementedError("TODO 19.4")


def spread(values, gap):
    """Positions for labels at values, moved apart so that no two are closer than gap (given): sorted, each pushed
    up from the one below it, then the whole set shifted down to keep its centre."""
    v = pd.Series(values, dtype=float)
    order = v.sort_values().index
    out = v.copy()
    last = -np.inf
    for i in order:
        out[i] = max(v[i], last + gap)
        last = out[i]
    return out - (out.mean() - v.mean())


def slope_chart(table, left, right):
    """A Figure with one Axes: for each row of table, a line from (0, table[left]) to (1, table[right]), with the
    row's name and value written beside each end (at heights from spread, so that the labels do not overlap);
    x ticks at 0 and 1 named left and right; no y axis."""
    # TODO 19.5: A slope chart
    raise NotImplementedError("TODO 19.5")


def bad_chart(p):
    """A chart that hides its message (given): the median sugars of each food group as bars in alphabetical
    order, each in a colour of a rainbow, explained by a legend, with no title and no units."""
    m = p.groupby("food_group", observed=True)["sugars"].median()
    fig, ax = plt.subplots(figsize=(7, 4))
    colours = plt.cm.rainbow(np.linspace(0, 1, len(m)))
    for i, (g, v) in enumerate(m.items()):
        ax.bar(i, v, color=colours[i], label=g)
    ax.set_xticks([])
    ax.legend(fontsize=7, ncols=2)
    return fig


def better_chart(p):
    """The same numbers, told: horizontal bars in one colour, sorted with the largest at the top, the groups named
    on the axis (no legend), the value at the end of each bar, x label "median sugars (g per 100 g)", and a title
    that states the finding: "Fruit products and sugary snacks carry the most sugar"."""
    # TODO 19.6: The same numbers, with their message
    raise NotImplementedError("TODO 19.6")
