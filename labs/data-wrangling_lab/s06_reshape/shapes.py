"""shapes.py (Session 6): reshaping tables. Every function takes Release 1 (labdata.load_release()) or a table
made from it.

    nova_by_group(p)            the share of each NOVA group in each food group (a cross-tabulation)
    grade_counts(p)             products by food group and Nutri-Score grade, with totals (a pivot table)
    medians_long(p, cols)       medians by group, subgroup and nutrient, as one Series with a three-level index
    one_group(m, group)         the part of that Series for one food group, as a subgroup x nutrient table
    yearly_report(p)            a table as reports print it: one row per group, columns "2023 n", "2023 sugars", ...
    tidy_report(r)              that table made tidy: one row per (group, year, measure)
    report_again(t)             the tidy table back in the report's shape, with two levels of columns
"""
import pandas as pd

MEASURES = {"n": ("code", "size"), "sugars": ("sugars", "median")}


def nova_by_group(p):
    """A DataFrame: rows the food groups that have products with a known NOVA group, columns the NOVA groups 1 to
    4, each row the shares of the four groups (summing to 1), rows sorted by the share of NOVA 4, largest first."""
    # TODO 6.1: Cross-tabulate, as shares of each row
    raise NotImplementedError("TODO 6.1")


def grade_counts(p):
    """A pivot table of counts of code: rows food groups (with a row "All"), columns the grades a to e (with a
    column "All"); a group without products of a grade has 0 there, not a missing value."""
    # TODO 6.2: A pivot table with totals
    raise NotImplementedError("TODO 6.2")


def medians_long(p, cols=("sugars", "salt", "fat")):
    """The medians of cols for each (food_group, food_subgroup) pair that has products, stacked into one Series
    whose index has three levels, food_group, food_subgroup and nutrient; a median that is missing is dropped."""
    # TODO 6.3: Stack the columns into a third level of the index
    raise NotImplementedError("TODO 6.3")


def one_group(m, group):
    """From medians_long: the medians of one food group as a DataFrame, rows its subgroups, columns the nutrients
    (in the order they appear in m)."""
    # TODO 6.4: Take one group with xs, and unstack the nutrients
    raise NotImplementedError("TODO 6.4")


def yearly_report(p, years=(2023, 2024, 2025)):
    """A table shaped as reports print it (given: the starting point of steps 6.5 and 6.6): one row per food group,
    and for each year the columns "YEAR n" (products added that year) and "YEAR sugars" (their median sugars)."""
    q = p[p["created"].dt.year.isin(years)].assign(year=p["created"].dt.year)
    t = q.groupby(["food_group", "year"], observed=True).agg(**MEASURES)
    wide = t.unstack("year")
    wide.columns = ["%d %s" % (y, m) for m, y in wide.columns]
    order = ["%d %s" % (y, m) for y in years for m in MEASURES]
    return wide[order].reset_index()


def tidy_report(r):
    """The report of yearly_report made tidy: columns food_group, year (int), measure ("n" or "sugars"), value
    (float); one row per cell of the report that holds a value, sorted by food_group, year, measure."""
    # TODO 6.5: Make the report tidy: melt, then split the column names
    raise NotImplementedError("TODO 6.5")


def report_again(t):
    """The tidy table back in a report's shape: rows food_group, columns two levels (year, measure), values from
    value; the columns sorted."""
    # TODO 6.6: Pivot back, with two levels of columns
    raise NotImplementedError("TODO 6.6")
