"""pipeline.py (Session 11): tidy pipelines, and what is fast in pandas.

    messy_summary(p)        a summary written step by step, as scripts often are (given)
    chained_summary(p)      the same summary as one chain of methods
    atwater_loop(p)         energy from fat, carbohydrates and protein, one row at a time in a Python loop
    atwater_apply(p)        the same with DataFrame.apply (given)
    atwater_vector(p)       the same with whole columns at once
    memory_table(p, cols)   the memory of some columns as text and as categories
    count_in_chunks(path, col, chunksize)   value counts of one column of a large file, read in pieces
"""
import pandas as pd

KCAL_PER_G = {"fat": 9, "carbohydrates": 4, "protein": 4}       # the factors of the Indian labelling rules


def messy_summary(p):
    """For the snacks (food groups ending in "snacks") with a known saturated fat: the number of products, the
    median energy and the median share of energy from fat, by subgroup, sorted by that share (given)."""
    df = p.copy()
    df = df[df["food_group"].astype(str).str.endswith("snacks")]
    df = df[df["saturated_fat"].notna()]
    df["fat_energy_share"] = 9 * df["fat"] / df["energy_kcal"]
    df2 = df.groupby("food_subgroup", observed=True).agg({"code": "size", "energy_kcal": "median",
                                                          "fat_energy_share": "median"})
    df2.columns = ["n", "energy", "fat_share"]
    df2 = df2.sort_values("fat_share", ascending=False)
    return df2


def chained_summary(p):
    """The same table as messy_summary, written as one chain: assign, query (or a boolean mask), groupby with
    named aggregation, sort_values. Nothing is assigned on the way."""
    # TODO 11.1: The same summary as one chain
    raise NotImplementedError("TODO 11.1")


def atwater_loop(p):
    """Energy in kcal from fat, carbohydrates and protein with the factors of KCAL_PER_G, computed in a Python
    loop over the rows (itertuples); a list of floats, one per row."""
    # TODO 11.2: One row at a time
    raise NotImplementedError("TODO 11.2")


def atwater_apply(p):
    """The same with DataFrame.apply, one row at a time (given)."""
    return p.apply(lambda r: 9 * r["fat"] + 4 * r["carbohydrates"] + 4 * r["protein"], axis=1)


def atwater_vector(p):
    """The same with whole columns: one expression, no loop; a Series with the index of p."""
    # TODO 11.3: Whole columns at once
    raise NotImplementedError("TODO 11.3")


def memory_table(p, cols=("brand", "brand_key", "food_group", "quantity_unit")):
    """A DataFrame indexed by cols: distinct (the number of different values), as_text (bytes when the column
    holds text, astype(str)) and as_category (bytes as a category), both from memory_usage(deep=True)."""
    # TODO 11.4: Text or category: what does each cost?
    raise NotImplementedError("TODO 11.4")


def count_in_chunks(path, col, chunksize=2000):
    """The value counts of the column col of the tab-separated file at path, read chunksize rows at a time and only
    that column (usecols): the counts of the pieces added up. Missing values are not counted; the result is
    sorted by count, largest first (ties by value)."""
    # TODO 11.5: Count a large file piece by piece
    raise NotImplementedError("TODO 11.5")
