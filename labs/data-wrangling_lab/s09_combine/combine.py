"""combine.py (Session 9): combining tables. Release 1 (India) meets a sample of the same database from other
countries, prepared by the same chain of Sessions 1 to 4.

    world_products()            the world sample, prepared exactly as Release 1 was
    stack_markets(india, world) both tables in one, with a column market, the categories kept
    join_counts(a, b, on)       how many rows each kind of join gives, and the rows only on one side
    shared_brands(india, world) the brands sold in India and elsewhere, with their numbers of products
    blowup(a, b, on)            what a join on a key that repeats on both sides does to the number of rows
    compare_markets(both, col, min_n)   the median of col in each subgroup, India against the world
"""
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s04_release")]
import labdata  # noqa: E402
import release  # noqa: E402

CATEGORIES = ["food_group", "food_subgroup", "nutriscore_grade"]


def world_products():
    """The products of the world sample (data/world_sample_raw.tsv.gz), through release.build_release with the
    food-groups taxonomy: the same columns and rules as Release 1."""
    # TODO 9.1: The same chain on new data
    raise NotImplementedError("TODO 9.1")


def stack_markets(india, world):
    """The rows of india and then of world in one DataFrame with a new index and a first column market ("India"
    or "world"). The columns of CATEGORIES are categories again (concat makes categories with different values
    plain text): food_group and food_subgroup with the values of both tables, nutriscore_grade ordered a to e."""
    # TODO 9.2: Stack the two tables, and keep the categories
    raise NotImplementedError("TODO 9.2")


def join_counts(a, b, on):
    """A dict with the numbers of rows of the inner, left, right and outer joins of a and b on the column on,
    and left_only and right_only: the rows of the outer join found only in a, only in b (merge's indicator)."""
    # TODO 9.3: Count what each kind of join keeps
    raise NotImplementedError("TODO 9.3")


def shared_brands(india, world):
    """The brand_keys with products in both tables: a DataFrame with columns brand_key, n_india, n_world, sorted
    by n_india + n_world, largest first (ties by brand_key). The join is one to one."""
    # TODO 9.4: The brands on both sides
    raise NotImplementedError("TODO 9.4")


def blowup(a, b, on):
    """(rows of a, rows of b, rows of the inner join on on, the same number computed from the counts of each key:
    the sum over the keys of count in a x count in b). pandas joins a missing key with the missing keys of the
    other side, so the missing key is counted as a key too."""
    # TODO 9.5: A many-to-many join, counted two ways
    raise NotImplementedError("TODO 9.5")


def compare_markets(both, col, min_n=30):
    """The median of col in each food_subgroup for each market: a DataFrame with columns India, world and
    difference (India - world), for the subgroups that have at least min_n values of col in each market, sorted
    by difference."""
    # TODO 9.6: India against the world, subgroup by subgroup
    raise NotImplementedError("TODO 9.6")
