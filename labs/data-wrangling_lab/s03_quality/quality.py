"""quality.py (Session 3): rules of quality, duplicates and missing values.

    gtin_valid(code)            True if a barcode's last digit is the right check digit (GTIN-8, -12, -13, -14)
    duplicate_flags(df)         True for each product that shares name, brand and pack size with another
    rule_range(df) ... rule_energy(df)   one rule of quality each: True where a product breaks it
    apply_rules(df)             a table of the rules broken, one column per rule
    reject_table(flags, codes)  the rules broken, one row for each (product, rule)
    missing_report(df, cols)    how many values of each column are missing
    missing_by(df, col, by)     the share of col that is missing in each group of by
    co_missing(df, cols)        for each pair of columns, the share of products missing both
    quality(conv)               the products kept and the rejects, with the flags added
"""
import pandas as pd

NUTRIENTS = ["fat", "saturated_fat", "trans_fat", "carbohydrates", "sugars", "added_sugars", "fibre", "protein",
             "salt"]
CORE = ["energy_kcal", "fat", "carbohydrates", "protein"]
TOL = 0.5            # g per 100 g: labels round their values, so a part may exceed its whole by this much
ENERGY_MAX = 900     # kcal per 100 g: pure fat; nothing can have more


def gtin_valid(code):
    """True if code (a string) has 8, 12, 13 or 14 digits and its last digit is the check digit of the others:
    from the right, the digits are weighted 3, 1, 3, 1, ...; the check digit makes the weighted sum a multiple
    of 10."""
    # TODO 3.1: The check digit of a barcode
    raise NotImplementedError("TODO 3.1")


def duplicate_flags(df):
    """A boolean Series: True for every product whose name (compared in lower case), brand_key, quantity_value
    and quantity_unit are all given and equal to those of another product. All the copies are flagged."""
    # TODO 3.2: Flag possible duplicates
    raise NotImplementedError("TODO 3.2")


def rule_range(df):
    """True where any value of NUTRIENTS is below 0 or above 100 g per 100 g."""
    # TODO 3.3: Rule: every nutrient between 0 and 100 g
    raise NotImplementedError("TODO 3.3")


def rule_parts(df):
    """True where a part is larger than its whole by more than TOL: sugars than carbohydrates, added sugars than
    sugars, saturated or trans fat than fat. A comparison with a missing value is not a violation."""
    # TODO 3.4: Rule: no part larger than its whole
    raise NotImplementedError("TODO 3.4")


def rule_sum(df):
    """True where fat + carbohydrates + protein is more than 100 + TOL g per 100 g (a missing value counts as 0)."""
    # TODO 3.5: Rule: the main nutrients cannot weigh more than the food
    raise NotImplementedError("TODO 3.5")


def rule_energy(df):
    """True where energy_kcal is below 0 or above ENERGY_MAX."""
    # TODO 3.6: Rule: energy between 0 and 900 kcal
    raise NotImplementedError("TODO 3.6")


RULES = {"range": rule_range, "parts": rule_parts, "sum": rule_sum, "energy": rule_energy}


def apply_rules(df, rules=RULES):
    """A DataFrame with the index of df and one boolean column for each rule of rules (in their order)."""
    # TODO 3.7: Apply every rule
    raise NotImplementedError("TODO 3.7")


def reject_table(flags, codes):
    """From the table of apply_rules and the barcodes of the same rows, a long table with columns code and rule:
    one row for each rule broken by each product, sorted by code and then by rule."""
    # TODO 3.8: The rejects as a long table
    raise NotImplementedError("TODO 3.8")


def missing_report(df, cols):
    """A DataFrame indexed by the columns cols, with missing (the count) and share (of all rows), most missing
    first."""
    # TODO 3.9: Count what is missing
    raise NotImplementedError("TODO 3.9")


def missing_by(df, col, by):
    """The share of missing values of col in each group of the column by (groups in their sorted order;
    products without a group are left out)."""
    # TODO 3.10: Is it missing more in some groups?
    raise NotImplementedError("TODO 3.10")


def co_missing(df, cols):
    """A square DataFrame over cols: entry (a, b) is the share of rows where both a and b are missing."""
    # TODO 3.11: Which values go missing together?
    raise NotImplementedError("TODO 3.11")


def quality(conv):
    """The converted table of Session 2, checked: returns (products, rejects). products holds the rows that give
    the four CORE values and break no rule, with the flags barcode_valid and possible_duplicate added; rejects
    holds, for the products that give the CORE values, every rule broken (code, rule)."""
    has_core = conv[CORE].notna().all(axis=1)
    d = conv[has_core].copy()
    flags = apply_rules(d)
    rejects = reject_table(flags, d["code"])
    keep = d[~flags.any(axis=1)].copy()
    keep["barcode_valid"] = keep["code"].map(gtin_valid).astype(bool)
    keep["possible_duplicate"] = duplicate_flags(keep)
    return keep.reset_index(drop=True), rejects
