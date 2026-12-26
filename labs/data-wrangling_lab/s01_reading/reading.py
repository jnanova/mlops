"""reading.py (Session 1): reading the raw export of Open Food Facts and taking a first look at it.

    read_raw(path)            the export as a DataFrame, with the barcode kept as text
    count_lines(path)         the number of data lines of a (gzipped) text file, without pandas
    columns_by_kind(columns)  the columns grouped by what the ends of their names say they hold
    fill_rate(df)             the share of non-missing values of each column, highest first
    select_columns(df)        the columns that the course keeps, under short names
    has_core_nutrition(df)    True for the products that give energy, fat, carbohydrates and protein
    top_brands(df, n)         the n brands with most products
    find_products(df, word)   the products whose name contains word, in any case
    product_by_code(df, code) one product, looked up by its barcode
"""
import gzip

import pandas as pd

# the columns of the export that the course keeps, and their short names
KEEP = {
    "code": "code", "product_name": "product_name", "brands": "brands", "quantity": "quantity",
    "serving_size": "serving_size", "serving_quantity": "serving_quantity",
    "pnns_groups_1": "pnns1", "pnns_groups_2": "pnns2", "food_groups_tags": "food_groups_tags",
    "nova_group": "nova_group", "nutriscore_grade": "nutriscore_grade", "nutriscore_score": "nutriscore_score",
    "energy-kcal_100g": "energy_kcal_raw", "energy-kj_100g": "energy_kj_raw", "energy_100g": "energy_100g_raw",
    "fat_100g": "fat", "saturated-fat_100g": "saturated_fat", "trans-fat_100g": "trans_fat",
    "carbohydrates_100g": "carbohydrates", "sugars_100g": "sugars", "added-sugars_100g": "added_sugars",
    "fiber_100g": "fibre", "proteins_100g": "protein", "salt_100g": "salt",
    "additives_n": "additives_n", "additives_tags": "additives_tags", "labels_tags": "labels_tags",
    "categories_tags": "categories_tags", "ingredients_text": "ingredients_text",
    "created_t": "created_t", "last_modified_t": "last_modified_t",
}
CORE = ["energy-kcal_100g", "fat_100g", "carbohydrates_100g", "proteins_100g"]
KINDS = {"nutrient": "_100g", "tags": "_tags", "time": "_t", "datetime": "_datetime", "url": "_url"}


def read_raw(path):
    """The export at path (tab-separated, possibly gzipped) as a DataFrame. The barcode is text."""
    # TODO 1.1: Read the export, keeping barcodes as text
    raise NotImplementedError("TODO 1.1")


def count_lines(path):
    """The number of lines of the file after its header line; a .gz file is read through gzip."""
    # TODO 1.2: Count the data lines without pandas
    raise NotImplementedError("TODO 1.2")


def columns_by_kind(columns):
    """A dict kind -> list of column names, in their order: one list for each kind of KINDS (the names ending
    in its suffix), and "other" for the names that end in none of them."""
    # TODO 1.3: Group the columns by the ends of their names
    raise NotImplementedError("TODO 1.3")


def fill_rate(df):
    """The share of non-missing values in each column (a float Series indexed by column name), highest first;
    columns with the same share keep their order."""
    # TODO 1.4: Measure how complete each column is
    raise NotImplementedError("TODO 1.4")


def select_columns(df):
    """The columns of KEEP, in that order, under their short names. A column of KEEP that is not in df is an
    error (KeyError) that names it."""
    # TODO 1.5: Keep the columns of the course, under short names
    raise NotImplementedError("TODO 1.5")


def has_core_nutrition(df):
    """A boolean Series: True where the four columns of CORE (energy in kcal, fat, carbohydrates, protein) are
    all given."""
    # TODO 1.6: Find the products with the core nutrition values
    raise NotImplementedError("TODO 1.6")


def top_brands(df, n=10):
    """The n most frequent values of the column brands, as a Series of counts; missing brands are not counted."""
    # TODO 1.7: Count the products of each brand
    raise NotImplementedError("TODO 1.7")


def find_products(df, word):
    """The rows whose product_name contains word, in any case; a missing name never matches."""
    # TODO 1.8: Search the product names
    raise NotImplementedError("TODO 1.8")


def product_by_code(df, code):
    """The row of the product with barcode code (a string), as a Series; a KeyError if there is none."""
    # TODO 1.9: Look up one product by its barcode
    raise NotImplementedError("TODO 1.9")
