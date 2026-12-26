"""review1.py (Session 12): a review of Units 1 and 2. Each function puts several steps of Sessions 1 to 11 to
work on one question.

    brand_report(p, name)        a brand typed any way: its products, by food group, with medians
    label_effect(p, labels, label, col)   do products with a label differ from the others of their subgroup?
    additive_class_share(p, adds, cls)    the share of products in each group with an additive of a class
    nova_medians(p, col)         the median of col by food group and NOVA group, as a table and as tidy rows
"""
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s02_types")]
import convert  # noqa: E402


def brand_report(p, name):
    """For the brand written name (any spelling: its brand key is compared): a DataFrame indexed by food group
    (products without a group under "(no group)"), with n, energy and sugars (medians), sorted by n, largest
    first; empty if the brand has no products."""
    # TODO 12.1: One brand, any spelling
    raise NotImplementedError("TODO 12.1")


def label_effect(p, labels, label, col):
    """For each food_subgroup with at least 5 products with the label and 5 without (and a value of col): the
    median of col with the label (column "with"), without it ("without"), and the difference; sorted by
    difference. labels is the labels table of Release 2."""
    # TODO 12.2: A label, compared within subgroups
    raise NotImplementedError("TODO 12.2")


def additive_class_share(p, adds, cls):
    """For each food group: the share of its products that list at least one additive of class cls (the
    additives table of Release 2), largest first."""
    # TODO 12.3: A share, from a join
    raise NotImplementedError("TODO 12.3")


def nova_medians(p, col):
    """(table, tidy): table has rows the food groups and columns the NOVA groups 1 to 4, holding the median of col;
    tidy has the same numbers as rows food_group, nova_group, median (missing cells dropped), sorted by group
    and then NOVA group."""
    # TODO 12.4: A table and its tidy form
    raise NotImplementedError("TODO 12.4")
