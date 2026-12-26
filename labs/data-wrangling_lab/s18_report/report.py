"""report.py (Session 18): an EDA report, written by a program, so that it can be made again whenever the data
change.

    md_table(df, digits)        a DataFrame as a Markdown table
    section(title, text, figure, table)   one section of a report, in Markdown
    build_report(p, folder)     a short report on one question, with its figures and tables, in folder/report.md
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s16_groups")]
import labplot  # noqa: E402

QUESTION = "Which kinds of salty snack carry the most salt, and how much does a pack hold?"


def md_table(df, digits=1):
    """df as a Markdown table: a header row with the index's name (or "") and the column names, a row of
    alignments ("|:--|" for the first column and for text columns, "--:" for numbers), then one row per row of
    df; floats with digits decimals, integers as they are, missing values written "-"."""
    # TODO 18.1: A table in Markdown
    raise NotImplementedError("TODO 18.1")


def section(title, text, figure=None, table=None):
    """A section of the report: "## title", a blank line, text; then, if figure (a path) is given, a blank line and
    "![title](figure)"; then, if table (a DataFrame) is given, a blank line and md_table(table). Ends with a
    newline."""
    # TODO 18.2: One section
    raise NotImplementedError("TODO 18.2")


def build_report(p, folder):
    """Writes folder/report.md and its figures in folder/figures/: a title "# " + QUESTION, a line on the data (how
    many salty snacks, from which release), then three sections: "Salt by subgroup" (a dot plot with intervals
    and its table), "Salt in a pack" (salt per pack, the products with a pack size in g), and "What the data
    cannot tell" (the limits). Returns the path of report.md."""
    # TODO 18.3: The whole report, from data to Markdown
    raise NotImplementedError("TODO 18.3")
