"""tags.py (Session 8): tags and taxonomies, and Release 2 of the data set.

    explode_tags(p, col)        a column of comma-separated tags as a long table: code, tag
    additive_table(tax)         the additives taxonomy (a dict read from JSON) as a table, one row per additive
    additives_long(p, tax)      the additives of each product, with their names and classes; and the unknown tags
    labels_long(p)              the English labels of each product: code, label
    ancestors(tag, cats)        every category above tag in the categories taxonomy
    under(p, cats, top)         True for each product with a category at or below top
    build_release2(p, add_tax)  the three tables of Release 2, from Release 1
"""
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s07_text")]
import ingredients  # noqa: E402
import labdata  # noqa: E402


def explode_tags(p, col):
    """A DataFrame with columns code and tag: one row for each tag of col (tags are separated by commas; spaces
    around a tag removed; empty tags dropped), in the order of p and then of the tags, with a new index."""
    # TODO 8.1: One row for each tag
    raise NotImplementedError("TODO 8.1")


def additive_table(tax):
    """The additives taxonomy as a DataFrame sorted by tag, with columns tag, e_number ("E" and the number of
    the entry's e_number, e.g. "E330"; missing if the entry has none), name (the English name without the
    "E330 - " in front), additive_class (the first class of additives_classes, without "en:"; missing if none)
    and vegetarian (the entry's value: "yes", "no" or "maybe"; missing if none)."""
    # TODO 8.2: The taxonomy of additives as a table
    raise NotImplementedError("TODO 8.2")


def additives_long(p, tax):
    """(long, unknown): long has columns code, tag, e_number, name, additive_class: one row for each additive tag
    of each product (explode_tags of additives_tags), joined many-to-one with additive_table(tax) (a tag not in
    the taxonomy keeps its row, with missing names); unknown counts the tags not in the taxonomy (a Series, tag
    -> count, largest first)."""
    # TODO 8.3: Join the additives with their names, and find the unknown tags
    raise NotImplementedError("TODO 8.3")


def labels_long(p):
    """The labels in English: columns code and label, one row for each tag of labels_tags that starts with
    "en:", with "en:" removed (en:vegetarian -> vegetarian)."""
    # TODO 8.4: The English labels
    raise NotImplementedError("TODO 8.4")


def ancestors(tag, cats):
    """The set of every tag above tag in the taxonomy cats (its parents, their parents, and so on), without tag
    itself; the empty set for a tag that is not in cats. A taxonomy may give a category several parents."""
    # TODO 8.5: Walk up the taxonomy
    raise NotImplementedError("TODO 8.5")


def under(p, cats, top):
    """A boolean Series with the index of p: True for each product that has a category tag equal to top or with
    top among its ancestors. Each different tag is looked up once."""
    # TODO 8.6: The products under a category
    raise NotImplementedError("TODO 8.6")


def build_release2(p, add_tax):
    """The three tables of Release 2, as a dict: "ingredients" (ingredients.ingredients_long), "additives" (the
    long table of additives_long) and "labels" (labels_long)."""
    return {"ingredients": ingredients.ingredients_long(p), "additives": additives_long(p, add_tax)[0],
            "labels": labels_long(p)}


def main(folder):
    p = labdata.load_release()
    add_tax = json.load(open(labdata.raw_path("additives.json"), encoding="utf-8"))
    for name, t in build_release2(p, add_tax).items():
        path = os.path.join(folder, "%s_r2.parquet" % name)
        t.to_parquet(path, index=False)
        print("wrote %-24s %7d rows, %d bytes" % (os.path.basename(path), len(t), os.path.getsize(path)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else labdata.RELEASE)
