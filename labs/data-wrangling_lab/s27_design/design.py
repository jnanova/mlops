"""design.py (Session 27): what a dashboard should say about itself. A chart of a selection is only as good as
the reader's sense of what was selected, how many products that is, and what is missing.

    describe(groups, worst, text)       the selection in words, for titles
    caveats(q, col, ...)                warnings that the selection itself calls for
    median_with_interval(q, col, ...)   a median, with its interval and its n, as a sentence
"""
import numpy as np

GRADES = ["a", "b", "c", "d", "e"]


def describe(groups, worst="e", text=""):
    """The selection in words: the groups joined by ", " with " and " before the last (or "no food group"); then
    "; Nutri-Score a" if worst is "a", else "; Nutri-Score a to <worst>"; then "; names with '<text>'" if text is
    not empty. Example: "Salty snacks and Sugary snacks; Nutri-Score a to c; names with 'chips'"."""
    # TODO 27.1: The selection, in words
    raise NotImplementedError("TODO 27.1")


def caveats(q, col, min_n=30, missing_max=0.2, brand_max=0.25):
    """A list of warnings, in this order, each a sentence:
    "No products are selected." (and nothing else) if q is empty; otherwise
    "Only N products: a few more could change these numbers." if q has fewer than min_n rows;
    "P% of these products have no value of COL; the charts leave them out." if more than missing_max of them miss
    col (P rounded to a whole number);
    "One brand, B, makes P% of these products." if the most common brand (brand_key) has more than brand_max of
    the rows (B the brand as written on the first of its products)."""
    # TODO 27.2: Warnings that the selection calls for
    raise NotImplementedError("TODO 27.2")


def median_with_interval(q, col, unit="g", b=1000, seed=0):
    """A sentence about the median of col in q: "median 26.0 g per 100 g (95% interval 25.5 to 27.1; n = 753)",
    with the percentile interval of b bootstrap medians (np.random.default_rng(seed), one rng.integers call of
    size (b, n), as in Session 23) and numbers to one decimal; "no values of COL" if q has none."""
    # TODO 27.3: A number, with how sure it is
    raise NotImplementedError("TODO 27.3")
