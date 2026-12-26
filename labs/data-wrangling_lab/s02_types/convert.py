"""convert.py (Session 2): types, units and text. Every column of the course gets the type that its values need.

    parse_quantity(s)     a pack size such as "500 g", "1 Kg", "2 x 200 ml" as a value in g or ml and its unit
    parse_serving(s)      a serving size such as "1 portion (27 g)" in the same way, preferring the part in brackets
    energy_kcal(df)       energy in kcal per 100 g from either unit, where it came from, and a flag for disagreement
    clean_text(s)         text with its Unicode form, spaces and empty values put right
    first_brand(s)        the first brand of a list such as "Mars, Snickers", as clean text
    brand_key(s)          a key for matching brands: "Haldiram's" and "HALDIRAMS" give "haldirams"
    grades(df)            Nutri-Score as an ordered category, NOVA as a small integer, food groups as categories
    timestamps(df)        the Unix times of the export as dates and times
    convert(sel)          the table of Session 1 (select_columns) with every column converted
"""
import re

import pandas as pd

# unit as written (lower case) -> (unit of the course, factor)
UNITS = {
    "g": ("g", 1), "gm": ("g", 1), "gms": ("g", 1), "gr": ("g", 1), "gram": ("g", 1), "grams": ("g", 1),
    "gramm": ("g", 1), "grammes": ("g", 1), "kg": ("g", 1000), "kgs": ("g", 1000), "mg": ("g", 0.001),
    "oz": ("g", 28.3495), "lb": ("g", 453.592), "lbs": ("g", 453.592),
    "ml": ("ml", 1), "cl": ("ml", 10), "l": ("ml", 1000), "lt": ("ml", 1000), "ltr": ("ml", 1000),
    "lit": ("ml", 1000), "litre": ("ml", 1000), "litres": ("ml", 1000), "liter": ("ml", 1000),
    "liters": ("ml", 1000),
}
# a number, possibly with a decimal comma, and one of the units, as a whole word; "2 x " in front multiplies
_ALT = "|".join(sorted(UNITS, key=len, reverse=True))
QUANTITY = r"(?:(?P<count>[0-9]+)\s*[x×*]\s*)?(?P<num>[0-9]+(?:[.,][0-9]+)?)\s*(?P<unit>" + _ALT + r")\b"
# Devanagari digits (a label may say 15 g as "१५g") -> 0 to 9; \d would match them too, but pandas cannot read them
DEVANAGARI = str.maketrans("०१२३४५६७८९", "0123456789")
KJ_PER_KCAL = 4.184
GRADES = ["a", "b", "c", "d", "e"]
NUTRIENTS = ["fat", "saturated_fat", "trans_fat", "carbohydrates", "sugars", "added_sugars", "fibre", "protein",
             "salt"]


def parse_quantity(s):
    """For a Series of strings, a DataFrame with the same index and two columns: value (float, in g or ml) and
    unit ("g" or "ml"). The first "number unit" of each string is used, with a multiplier "N x" in front of it;
    case does not matter, a decimal comma counts as a point, and Devanagari digits count as 0 to 9. Where nothing
    is found both are missing."""
    # TODO 2.1: Find the first number with a unit, and convert it to g or ml
    raise NotImplementedError("TODO 2.1")


def parse_serving(s):
    """Like parse_quantity for serving sizes, but the part in brackets wins when it holds a quantity:
    "1 portion (27 g)" is 27 g and "100 ml (56 g)" is 56 g."""
    # TODO 2.2: Prefer the quantity in brackets
    raise NotImplementedError("TODO 2.2")


def energy_kcal(df):
    """From the columns energy_kcal_raw and energy_kj_raw, a DataFrame with
    energy_kcal      kcal per 100 g: the kcal value when it is given, otherwise kJ / 4.184;
    energy_source    "kcal" or "kJ" (text), missing when neither is given;
    energy_mismatch  True where both are given and kJ / kcal is more than 10% away from 4.184."""
    # TODO 2.3: Energy in kcal from either unit, with its source and a check
    raise NotImplementedError("TODO 2.3")


def clean_text(s):
    """Text in Unicode normal form NFKC, every run of white space made one space, no spaces at the ends, and
    empty strings made missing."""
    # TODO 2.4: Clean a column of text
    raise NotImplementedError("TODO 2.4")


def first_brand(s):
    """The first brand of a comma-separated list, as clean text."""
    # TODO 2.5: The first brand of a list
    raise NotImplementedError("TODO 2.5")


def brand_key(s):
    """A key for matching the brands of s: the first brand, in lower case (casefold), accents removed, and only
    the letters a to z and the digits kept. A brand with nothing left is missing."""
    # TODO 2.6: A key that matches the ways a brand is written
    raise NotImplementedError("TODO 2.6")


def grades(df):
    """A DataFrame with nutriscore_grade (an ordered category a < b < c < d < e; other values missing),
    nutriscore_score and nova_group (nullable integers, "Int16" and "Int8"), and pnns1, pnns2 (categories; the
    value "unknown" made missing)."""
    # TODO 2.7: Grades as ordered categories, groups as categories
    raise NotImplementedError("TODO 2.7")


def timestamps(df):
    """created and last_modified: the Unix times (seconds) created_t and last_modified_t as datetimes (UTC)."""
    # TODO 2.8: Unix times as dates
    raise NotImplementedError("TODO 2.8")


def convert(sel):
    """The selected columns of Session 1, converted: one row for each row of sel, in the columns of COLUMNS."""
    q = parse_quantity(sel["quantity"]).add_prefix("quantity_")
    sv = parse_serving(sel["serving_size"]).add_prefix("serving_")
    out = pd.concat([
        sel[["code"]],
        pd.DataFrame({"product_name": clean_text(sel["product_name"]), "brand": first_brand(sel["brands"]),
                      "brand_key": brand_key(sel["brands"])}),
        q, sv, grades(sel), sel[["food_groups_tags"]], energy_kcal(sel), sel[NUTRIENTS],
        pd.DataFrame({"additives_n": sel["additives_n"].astype("Int16"),
                      "ingredients_text": clean_text(sel["ingredients_text"])}),
        sel[["additives_tags", "labels_tags", "categories_tags"]], timestamps(sel)], axis=1)
    return out[COLUMNS]


COLUMNS = ["code", "product_name", "brand", "brand_key", "quantity_value", "quantity_unit", "serving_value",
           "serving_unit", "pnns1", "pnns2", "food_groups_tags", "nova_group", "nutriscore_grade",
           "nutriscore_score", "energy_kcal", "energy_source", "energy_mismatch"] + NUTRIENTS + \
          ["additives_n", "ingredients_text", "additives_tags", "labels_tags", "categories_tags", "created",
           "last_modified"]
