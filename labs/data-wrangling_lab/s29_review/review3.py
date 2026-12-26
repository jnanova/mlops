"""review3.py (Session 29): a review of the whole course on one question: how many products are "high" in fat,
saturated fat, sugars or salt, and in which food groups?

The thresholds are those of the UK front-of-pack guidance (Department of Health and Food Standards Agency, 2016),
per 100 g of a food or per 100 ml of a drink. India has no final front-of-pack rule yet, so this is one
reasonable yardstick, not the law of the land. Only the per-100 g rule is used (not the per-portion one).

    high_in(p)                one True/False column per nutrient: above the "high" threshold
    high_count_shares(p, flags, groups)   the share of products of each group high in 0, 1, 2, 3 or 4 nutrients
    high_count_chart(shares, title)       100% bars, ordered, labelled, passing chart_lint
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common")]
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# "high" above these values (g per 100 g of food, per 100 ml of drink)
HIGH_FOOD = {"fat": 17.5, "saturated_fat": 5.0, "sugars": 22.5, "salt": 1.5}
HIGH_DRINK = {"fat": 8.75, "saturated_fat": 2.5, "sugars": 11.25, "salt": 0.75}
# a sequential scheme for a count: light for 0, dark for 4 (ColorBrewer Oranges)
COUNT_COLOURS = ["#FEEDDE", "#FDBE85", "#FD8D3C", "#E6550D", "#A63603"]


def high_in(p):
    """A DataFrame with p's index and one column per nutrient of HIGH_FOOD (in that order): True where the value
    is above its threshold, HIGH_DRINK for the products whose quantity_unit is "ml" and HIGH_FOOD for the
    others; missing (pd.NA, dtype "boolean") where the value is missing."""
    # TODO 29.1: A rule, applied to every product
    raise NotImplementedError("TODO 29.1")


def high_count_shares(p, flags, groups):
    """For the products of p whose four flags are all known: the share of each food group of groups (rows, in
    that order) high in 0, 1, 2, 3 and 4 nutrients (columns 0 to 4, rows adding up to 1), and a last column "n",
    the number of such products in the group."""
    # TODO 29.2: Count the flags, then share them out
    raise NotImplementedError("TODO 29.2")


def high_count_chart(shares, title):
    """A Figure with one Axes: horizontal 100% stacked bars of the shares for 0 to 4 (COUNT_COLOURS, left to
    right), the first row at the top; each segment of 8% or more labelled inside with its count (white text on the
    two darkest colours); y tick labels "group (n = N)", y label "food group", x label "share of products", x
    from 0 to 1; a legend above the Axes with the title "high in how many of fat, saturates, sugars, salt", one
    row of five entries; the title title."""
    # TODO 29.3: The answer, in one honest chart
    raise NotImplementedError("TODO 29.3")
