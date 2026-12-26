"""interactive.py (Session 21): interactive charts with Plotly Express. A figure is a description (a dict of data
and layout) that a browser draws; hovering, zooming and choosing what to show come with it.

    scatter_px(p, groups)       carbohydrates against fat, coloured by group, every product named on hover
    hist_px(p, col, groups)     histograms of col by group, with a box plot in the margin
    box_px(p, col, by)          box plots of col by subgroup, sorted by median
    tidy_look(fig, title)       one look for every chart of the course: template, title, fonts
    save_html(fig, path)        a page that works without the internet
"""
import os
import sys

import plotly.express as px

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labplot import PALETTE  # noqa: E402  (Okabe-Ito, as in Session 20)

GROUP_ORDER = ["Beverages", "Cereals and potatoes", "Fats and sauces", "Milk and dairy products", "Salty snacks",
               "Sugary snacks"]


def scatter_px(p, groups=GROUP_ORDER):
    """A px.scatter of fat (y) against carbohydrates (x) for the products of the food groups of groups, coloured by
    food_group in that order (category_orders) with the Okabe-Ito colours (PALETTE), with the product's name as the
    hover name and brand and energy_kcal in the hover data; opacity 0.5."""
    # TODO 21.1: A scatter plot that names every point
    raise NotImplementedError("TODO 21.1")


def hist_px(p, col, groups):
    """A px.histogram of col for the products of groups, one Okabe-Ito colour per group (overlaid, opacity 0.6, barmode
    "overlay"), with a box plot of each group in the top margin (marginal="box")."""
    # TODO 21.2: Histograms, with boxes in the margin
    raise NotImplementedError("TODO 21.2")


def box_px(p, col, group):
    """A px.box of col (x) for each food_subgroup (y) of the food group group, the subgroups ordered by their
    median of col (smallest at the bottom), with the outlying points shown (points="outliers") and named on
    hover."""
    # TODO 21.3: Box plots, in a sensible order
    raise NotImplementedError("TODO 21.3")


def tidy_look(fig, title):
    """fig with the template "simple_white", the title title, the font size 13, the legend title "food group",
    and a white hover label; returns fig."""
    # TODO 21.4: One look for every chart
    raise NotImplementedError("TODO 21.4")


def save_html(fig, path):
    """Writes fig to path as a complete HTML page with plotly's JavaScript inside it (include_plotlyjs=True), so
    that the page works without the internet; makes the folder if needed; returns path."""
    # TODO 21.5: A page that works offline
    raise NotImplementedError("TODO 21.5")
