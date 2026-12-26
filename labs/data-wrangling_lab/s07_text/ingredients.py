"""ingredients.py (Session 7): text. The lists of ingredients of Release 1 become a long table, one row for each
ingredient of each product, with its rank in the list and its percentage when the label gives one.

    normalise(s)          the lists in lower case, with one kind of bracket and without "ingredients:"
    split_top(text)       one list split at the commas (and semicolons, and full stops) that are not in brackets
    percent(items)        the first percentage of each item, as a number
    base_name(items)      an item without its brackets, percentages and stray punctuation
    canonical(names)      one name for each ingredient: one form for each word, and one name for synonyms
    ingredients_long(p)   the long table: code, rank, ingredient, percent
    mentions(p, pattern)  True for each product whose list matches a regular expression
"""
import re  # noqa: F401  (you may need it)

import pandas as pd

# names that mean the same ingredient -> the name the course uses
SYNONYMS = {
    "maida": "refined wheat flour", "refined flour": "refined wheat flour",
    "wheat flour refined": "refined wheat flour",
    "atta": "whole wheat flour", "wheat flour atta": "whole wheat flour", "whole wheat flour atta": "whole wheat flour",
    "salt iodised": "iodised salt", "iodised salt": "iodised salt", "lodised salt": "iodised salt",
    "edible common salt": "salt", "common salt": "salt", "sugar": "sugar", "suger": "sugar",
    "palmolein": "palmolein oil", "refined palmolein": "palmolein oil", "refined palmolein oil": "palmolein oil",
    "edible vegetable oil": "vegetable oil", "refined vegetable oil": "vegetable oil",
    "lodized salt": "iodised salt", "spices condiments": "spices and condiments",
    "invert syrup": "invert sugar syrup",
}
# one form for each word: British spellings, and the singular of the names of classes of additives
WORDS = {"iodized": "iodised", "flavor": "flavour", "flavors": "flavour", "flavours": "flavour",
         "flavoring": "flavouring", "color": "colour", "colors": "colour", "colours": "colour", "fiber": "fibre",
         "stabilizer": "stabiliser", "stabilizers": "stabiliser", "stabilisers": "stabiliser",
         "regulators": "regulator", "emulsifiers": "emulsifier", "preservatives": "preservative",
         "thickeners": "thickener", "agents": "agent", "antioxidants": "antioxidant", "sweeteners": "sweetener"}


def normalise(s):
    """For a Series of ingredient lists: NFKC form, lower case (casefold), [ ] and { } made ( ), a leading
    "ingredients:" (or "ingredient -") removed, runs of white space made one space, and spaces and full stops
    at the ends removed."""
    # TODO 7.1: One form for every list
    raise NotImplementedError("TODO 7.1")


def split_top(text):
    """The items of one list (a str): split at every ",", ";" and ". " (a full stop and a space) that is not
    inside brackets; items stripped of spaces; empty items dropped. A closing bracket without an opening one
    is ignored. A missing list (not a str) gives []."""
    # TODO 7.2: Split at the commas outside brackets
    raise NotImplementedError("TODO 7.2")


def percent(items):
    """For a Series of items: the first number followed by "%" in each (a float; missing if there is none)."""
    # TODO 7.3: The percentage of an item
    raise NotImplementedError("TODO 7.3")


def base_name(items):
    """For a Series of items: each without the parts in brackets (inner brackets first, until none is left;
    then anything after an unclosed "("), without percentages, with every character that is not a letter or a
    space made a space, the words "and" and "contains" removed at the start, and spaces tidied."""
    # TODO 7.4: The name of an item, without what is in brackets
    raise NotImplementedError("TODO 7.4")


def canonical(names):
    """For a Series of base names: each word of WORDS replaced by its form there (whole words only), then the
    names of SYNONYMS replaced by the course's name."""
    # TODO 7.5: One name for one ingredient
    raise NotImplementedError("TODO 7.5")


def ingredients_long(p):
    """The long table of the ingredients of the products of p: columns code, rank (1 for the first item of the
    list), ingredient (canonical(base_name(item))) and percent (of the item); one row for each item whose
    ingredient is not empty, sorted by code and rank. rank counts every item, including those dropped."""
    # TODO 7.6: Explode the lists into a long table
    raise NotImplementedError("TODO 7.6")


def mentions(p, pattern):
    """True for each product whose normalised list matches the regular expression pattern; False where there is
    no list."""
    # TODO 7.7: Which lists mention it?
    raise NotImplementedError("TODO 7.7")
