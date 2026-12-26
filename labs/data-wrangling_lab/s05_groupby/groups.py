"""groups.py (Session 5): split, apply, combine. Every function takes Release 1 (labdata.load_release()).

    group_sizes(p)              products in each food group, the products without a group counted too
    group_medians(p, cols)      the median of each column of cols in each food group
    group_profile(p)            several summaries of each food group at once, with named aggregation
    brand_names(p)              the most common spelling of each brand_key
    big_brands(p, min_n)        brands with at least min_n products, and three summaries of each
    within_group(p, col)        each product against the others of its subgroup: difference from the median, rank
    top_per_group(p, col, n)    the n products of each food group with the highest values of col
"""
import pandas as pd

NUTRIENTS7 = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]


def group_sizes(p):
    """The number of products in each food group, largest first, as a Series indexed by group name; the products
    without a group are counted under the name "(no group)"."""
    # TODO 5.1: Count the products of each group
    raise NotImplementedError("TODO 5.1")


def group_medians(p, cols=NUTRIENTS7):
    """A DataFrame: one row for each food group that has products (sorted by name), one column for each of cols,
    holding the median of that column in that group. Products without a group are left out."""
    # TODO 5.2: The median of each nutrient in each group
    raise NotImplementedError("TODO 5.2")


def share_nova4(s):
    """The share of NOVA group 4 among the products of s whose NOVA group is known (missing if none is known)."""
    known = s.dropna()
    return (known == 4).mean() if len(known) else float("nan")


def q90(s):
    """The 90th percentile of s."""
    return s.quantile(0.9)


def group_profile(p):
    """For each food group (rows sorted by name), with named aggregation: n (products), energy (median kcal),
    sugars_median, sugars_q90 (90th percentile, with q90), salt_median, and nova4 (with share_nova4)."""
    # TODO 5.3: Many summaries at once, with names
    raise NotImplementedError("TODO 5.3")


def brand_names(p):
    """A Series indexed by brand_key (sorted): the spelling of brand used most often for that key; when two
    spellings are used equally often, the one that comes first in sorted order."""
    # TODO 5.4: The usual spelling of each brand
    raise NotImplementedError("TODO 5.4")


def big_brands(p, min_n=50):
    """For the brands (brand_key) with at least min_n products, found with groupby(...).filter: n, sugars (the
    median) and nova4 (share_nova4), and name (the usual spelling, from brand_names); sorted by n, largest
    first, indexed by brand_key."""
    # TODO 5.5: Keep the big brands, then summarise them
    raise NotImplementedError("TODO 5.5")


def within_group(p, col):
    """A DataFrame with the index of p: diff, the value of col minus the median of col in the product's
    food_subgroup, and pct, its percentile rank (0 to 1) in that subgroup (rank(pct=True)). Missing for products
    without a subgroup or without a value."""
    # TODO 5.6: Each product against its own subgroup
    raise NotImplementedError("TODO 5.6")


def top_per_group(p, col, n=3):
    """The n rows of each food group with the largest values of col (ties in order of code), groups in order of
    name, and within a group largest first; columns food_group, product_name, brand, col."""
    # TODO 5.7: The largest values in each group
    raise NotImplementedError("TODO 5.7")
