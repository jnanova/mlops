"""release.py (Session 4): joins and reshaping, and the first release of the data set.

    taxonomy_table(tax)            the food-groups taxonomy (a dict read from JSON) as a table: tag, name, parent
    group_tags(s)                  the group and subgroup tags of the column food_groups_tags
    add_food_groups(df, tax)       the names of the food group and subgroup, joined from the taxonomy
    name_mismatches(df)            where the export's own group names (pnns1) differ from the taxonomy's
    nutrients_long(df)             the nutrients in long form: one row for each (product, nutrient) given
    nutrient_summary(long, meta)   for each nutrient: its label and unit (joined from meta), count, median, maximum
    wide_again(long, codes)        the long form back in wide form, one row for each code
    build_release(raw)             the raw export -> (products, rejects): Sessions 1 to 4 in one chain
    write_release(products, rejects, summary, folder)   the release files, with the data dictionary
"""
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("common", "s01_reading", "s02_types", "s03_quality"):
    sys.path.insert(0, os.path.join(HERE, "..", d))
import convert  # noqa: E402
import labdata  # noqa: E402
import quality  # noqa: E402
import reading  # noqa: E402

NUTRIENTS = ["energy_kcal"] + convert.NUTRIENTS
# what each nutrient is, its unit, and whether the Food Safety and Standards (Labelling and Display) Regulations,
# 2020, require it on the label of a packaged food
NUTRIENT_META = pd.DataFrame([
    ("energy_kcal", "Energy", "kcal", "yes"), ("fat", "Total fat", "g", "yes"),
    ("saturated_fat", "Saturated fat", "g", "yes"), ("trans_fat", "Trans fat", "g", "yes"),
    ("carbohydrates", "Carbohydrate", "g", "yes"), ("sugars", "Total sugars", "g", "yes"),
    ("added_sugars", "Added sugars", "g", "yes"), ("fibre", "Dietary fibre", "g", "no"),
    ("protein", "Protein", "g", "yes"), ("salt", "Salt (sodium x 2.5)", "g", "as sodium"),
], columns=["nutrient", "label", "unit", "required"])

RELEASE_COLUMNS = ["code", "product_name", "brand", "brand_key", "quantity_value", "quantity_unit",
                   "serving_value", "serving_unit", "food_group", "food_subgroup", "nova_group", "nutriscore_grade",
                   "nutriscore_score", "energy_kcal", "energy_source", "energy_mismatch"] + convert.NUTRIENTS + \
                  ["additives_n", "ingredients_text", "additives_tags", "labels_tags", "categories_tags",
                   "barcode_valid", "possible_duplicate", "created", "last_modified"]


def taxonomy_table(tax):
    """The taxonomy tax (a dict tag -> {"name": {"en": ...}, "parents": [...]}) as a DataFrame with columns tag,
    name (the English name, in NFKC form, with the low quotation mark "‚" (U+201A) made a comma) and parent (the
    first parent's tag; missing for a top-level group), sorted by tag."""
    # TODO 4.1: The taxonomy as a table
    raise NotImplementedError("TODO 4.1")


def group_tags(s):
    """From food_groups_tags ("en:sugary-snacks,en:biscuits-and-cakes"), a DataFrame with the index of s and
    columns group_tag (the first tag) and subgroup_tag (the second; missing if there is none)."""
    # TODO 4.2: Split the tags of the food groups
    raise NotImplementedError("TODO 4.2")


def add_food_groups(df, tax):
    """df with two columns added: food_group and food_subgroup, the taxonomy's names of group_tag and
    subgroup_tag (left joins, so that every row of df stays, in its order and with its index; a tag that is not
    in the taxonomy gives a missing name). The joins must be many to one."""
    # TODO 4.3: Join the names of the groups
    raise NotImplementedError("TODO 4.3")


def name_mismatches(df):
    """The pairs (pnns1, food_group) that differ, where both are given, with the number of products of each:
    a DataFrame with columns pnns1, food_group, n, most products first."""
    # TODO 4.4: Where do the two names of a group differ?
    raise NotImplementedError("TODO 4.4")


def nutrients_long(df):
    """The columns NUTRIENTS of df in long form: columns code, nutrient, value; one row for each value that is
    given, ordered by nutrient (in the order of NUTRIENTS) and then by the order of df."""
    # TODO 4.5: Melt the nutrients into long form
    raise NotImplementedError("TODO 4.5")


def nutrient_summary(long, meta=NUTRIENT_META):
    """For each nutrient of long: label, unit and required (joined from meta, which must hold each nutrient
    once), and n (values given), median and max; indexed by nutrient, in the order of NUTRIENTS."""
    # TODO 4.6: Join what each nutrient is, and summarise it
    raise NotImplementedError("TODO 4.6")


def wide_again(long, codes):
    """The long form back in wide form: a DataFrame indexed by codes (every code, in that order, even one with
    no value given) with one column for each nutrient of NUTRIENTS, in that order."""
    # TODO 4.7: Pivot back to wide form
    raise NotImplementedError("TODO 4.7")


def build_release(raw, tax):
    """Release 1 from the raw export and the food-groups taxonomy: (products, rejects). products: the products of
    quality(), with the food groups joined, in the columns RELEASE_COLUMNS, sorted by code, with a new index
    0, 1, 2, ...; rejects as quality() gives it."""
    # TODO 4.8: The whole chain, from the raw export to the release
    raise NotImplementedError("TODO 4.8")


def write_release(products, rejects, summary, folder):
    """Writes into folder (made if needed): products_r1.parquet (without the index), products_r1.csv.gz,
    rejects_r1.csv and DATA_DICTIONARY_r1.md (from make_dictionary). Returns the list of paths written."""
    # TODO 4.9: Write the release
    raise NotImplementedError("TODO 4.9")


DESCRIBE = {
    "code": "barcode (GTIN), as text; the key of every table of the release",
    "product_name": "name of the product, as entered, in Unicode NFKC form",
    "brand": "first brand listed, as written", "brand_key": "brand for matching: lower case, a-z and 0-9 only",
    "quantity_value": "pack size, in quantity_unit", "quantity_unit": "g or ml",
    "serving_value": "serving size, in serving_unit", "serving_unit": "g or ml",
    "food_group": "food group (Open Food Facts taxonomy, from food_groups_tags)",
    "food_subgroup": "food subgroup (same taxonomy)", "nova_group": "NOVA group 1 to 4 (degree of processing)",
    "nutriscore_grade": "Nutri-Score grade, ordered a < b < c < d < e",
    "nutriscore_score": "Nutri-Score points (lower is better)",
    "energy_kcal": "energy, kcal per 100 g (or 100 ml); from kJ / 4.184 where only kJ was given",
    "energy_source": "kcal or kJ: the unit in which energy was given",
    "energy_mismatch": "True if both kJ and kcal were given and disagree by more than 10%",
    "fat": "g per 100 g", "saturated_fat": "g per 100 g", "trans_fat": "g per 100 g",
    "carbohydrates": "g per 100 g", "sugars": "g per 100 g (total sugars)", "added_sugars": "g per 100 g",
    "fibre": "g per 100 g (not required on Indian labels)", "protein": "g per 100 g",
    "salt": "g per 100 g (sodium x 2.5)", "additives_n": "number of additives found in the ingredients",
    "ingredients_text": "list of ingredients, as entered", "additives_tags": "additives, as tags (en:e330, ...)",
    "labels_tags": "labels and marks, as tags (en:vegetarian, ...)", "categories_tags": "categories, as tags",
    "barcode_valid": "True if the barcode's check digit is right",
    "possible_duplicate": "True if another product has the same name, brand and pack size",
    "created": "when the product was added (UTC)", "last_modified": "when it was last changed (UTC)",
}


def make_dictionary(products, rejects, summary):
    """The data dictionary of Release 1, in Markdown."""
    lines = ["# Release 1: packaged foods sold in India (Open Food Facts)", "",
             "Rows: %d products (one row each), sorted by code. Rejected: %d products (see rejects_r1.csv)."
             % (len(products), rejects["code"].nunique()), "",
             "CLEAN, NOT PREPROCESSED: values are as the labels give them, or missing. Nothing is imputed, scaled,",
             "encoded or split. Missing means 'not given on the label or not entered'.", "",
             "Data from Open Food Facts (https://world.openfoodfacts.org), Open Database License (ODbL) v1.0;",
             "contents under the Database Contents License (DbCL) v1.0. See data/PROVENANCE.txt.", "",
             "| column | type | given | description |", "|:--|:--|--:|:--|"]
    for c in products.columns:
        lines.append("| %s | %s | %d | %s |" % (c, products[c].dtype, products[c].notna().sum(), DESCRIBE.get(c, "")))
    lines += ["", "## Nutrients", "", "| nutrient | label | unit | required on Indian labels | given | median | max |",
              "|:--|:--|:--|:--|--:|--:|--:|"]
    for n, r in summary.iterrows():
        lines.append("| %s | %s | %s | %s | %d | %.1f | %.1f |" % (n, r["label"], r["unit"], r["required"], r["n"],
                                                                 r["median"], r["max"]))
    return "\n".join(lines) + "\n"


def main(folder):
    raw = reading.read_raw(labdata.raw_path("india_raw.tsv.gz"))
    tax = json.load(open(labdata.raw_path("food_groups.json"), encoding="utf-8"))
    products, rejects = build_release(raw, tax)
    summary = nutrient_summary(nutrients_long(products))
    for p in write_release(products, rejects, summary, folder):
        print("wrote %-24s %9d bytes" % (os.path.basename(p), os.path.getsize(p)))
    print("Release 1: %d products, %d columns; %d products rejected"
          % (len(products), products.shape[1], rejects["code"].nunique()))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else labdata.RELEASE)
