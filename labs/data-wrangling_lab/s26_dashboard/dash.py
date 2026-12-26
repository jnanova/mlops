"""dash.py (Session 26): the tables and charts of the dashboard, as functions that a test can call.

    subgroup_table(q)              one row per subgroup of the selection: counts and medians
    scatter_chart(q, x, y)         an interactive scatter of two nutrients, coloured by food group
    with_reference(q, p, col)      the selection and the whole data set, stacked, for a comparison
    ecdf_chart(q, p, col)          the selection against all products, as two ECDFs
"""
import os
import sys

import pandas as pd
import plotly.express as px

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labplot import PALETTE  # noqa: E402

NUTRIENTS = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "fibre", "protein", "salt"]
UNITS = {"energy_kcal": "kcal per 100 g"}


def axis_title(col):
    """The axis title of a nutrient: "energy_kcal (kcal per 100 g)", "sugars (g per 100 g)"."""
    return "%s (%s)" % (col, UNITS.get(col, "g per 100 g"))


def subgroup_table(q):
    """One row per food_subgroup of q (products without one left out): "products", the medians of energy_kcal,
    sugars and salt (named so), and "nova4" (the share of NOVA 4 among those with a known NOVA group); sorted by
    products, largest first (ties by name)."""
    # TODO 26.1: A table that answers "what is in my selection?"
    raise NotImplementedError("TODO 26.1")


def scatter_chart(q, x, y):
    """A px.scatter of y against x for q, coloured by food_group (as text) with the Okabe-Ito PALETTE in the order
    of the sorted groups, the product_name as the hover name and brand in the hover data, opacity 0.6, template
    "simple_white", axis titles from axis_title, the legend title "food group"."""
    # TODO 26.2: The main chart
    raise NotImplementedError("TODO 26.2")


def with_reference(q, p, col):
    """A DataFrame with the columns col and "set": the known values of col of q with set "selection", followed by
    the known values of col of all of p with set "all products" (index reset)."""
    # TODO 26.3: The selection and a reference
    raise NotImplementedError("TODO 26.3")


def ecdf_chart(q, p, col):
    """A px.ecdf of col by set from with_reference(q, p, col), "selection" in PALETTE[0] and "all products" in
    grey (#999999), template "simple_white", the x axis title from axis_title, the y axis title "share of
    products at or below"."""
    # TODO 26.4: Selection against all, honestly
    raise NotImplementedError("TODO 26.4")
