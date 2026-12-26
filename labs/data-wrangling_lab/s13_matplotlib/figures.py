"""figures.py (Session 13): matplotlib's model of a figure. A Figure holds Axes; an Axes holds the artists that
draw: bars, lines, points, text. Every function draws on Axes of its own and returns the Figure (or the Axes).

    energy_hist(p)            a histogram of energy, with its labels and title
    four_panels(p, cols)      a grid of 2 x 2 Axes, one histogram in each, with a title for the whole figure
    group_counts_bar(p)       a bar chart drawn by pandas, on an Axes we give it
    mark_value(ax, x, text)   a vertical line at x, with a note
    save_formats(fig, base)   the same figure as PNG, SVG and PDF
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

FOUR = ["energy_kcal", "fat", "carbohydrates", "protein"]
UNITS = {"energy_kcal": "kcal per 100 g"}


def energy_hist(p):
    """A Figure with one Axes: a histogram of energy_kcal with bins 25 kcal wide from 0 to 925, x label
    "energy (kcal per 100 g)", y label "products", and a title that gives the number of products."""
    # TODO 13.1: A figure, an Axes, a histogram, and its labels
    raise NotImplementedError("TODO 13.1")


def four_panels(p, cols=FOUR):
    """A Figure with a grid of 2 x 2 Axes (plt.subplots(2, 2)), Axes i holding a histogram of cols[i] with 30
    bins and the column's name as its title; the y axes shared; one title for the figure: "Four nutrients"."""
    # TODO 13.2: A grid of Axes
    raise NotImplementedError("TODO 13.2")


def group_counts_bar(p):
    """An Axes of a new Figure with a horizontal bar chart, drawn by pandas (Series.plot.barh with ax=...), of the
    number of products in each food group, smallest at the bottom; x label "products", no y label."""
    # TODO 13.3: Let pandas draw, on our Axes
    raise NotImplementedError("TODO 13.3")


def mark_value(ax, x, text):
    """Draws a dashed vertical line at x across the Axes and the note text near its top (ax.annotate, with the
    point (x, 0.95) in the coordinates "data" for x and "axes fraction" for y); returns ax."""
    # TODO 13.4: A line and a note
    raise NotImplementedError("TODO 13.4")


def save_formats(fig, base, dpi=150):
    """Saves fig as base.png (dpi dots per inch), base.svg and base.pdf, makes the folder of base if needed, and
    returns the three paths in that order."""
    # TODO 13.5: Save for the screen and for print
    raise NotImplementedError("TODO 13.5")
