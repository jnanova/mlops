"""Tests of reading.py (Session 1). Run: make test (or python3 test_reading.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, raises, report  # noqa: E402
import reading as r  # noqa: E402

RAW = labdata.raw_path("india_raw.tsv.gz")

# 1.1 the export, with barcodes as text
df = r.read_raw(RAW)
check_eq(df.shape, (26462, 208), "the shape of the export")
check(pd.api.types.is_string_dtype(df["code"]), "the barcode column holds text")
check_eq(int(df["code"].str.startswith("0").sum()), 2018, "barcodes that start with 0 (their zeros kept)")
check_eq(df.loc[0, "code"], "00024907", "the first barcode")
check(pd.api.types.is_float_dtype(df["fat_100g"]), "fat per 100 g is a number")

# 1.2 the lines of the file, counted without pandas: no row was lost or merged while reading
check_eq(r.count_lines(RAW), len(df), "data lines of the file")

# 1.3 the columns by the ends of their names
kinds = r.columns_by_kind(df.columns)
check_eq(sorted(kinds), ["datetime", "nutrient", "other", "tags", "time", "url"], "the kinds")
check_eq({k: len(v) for k, v in kinds.items()},
         {"nutrient": 123, "tags": 18, "time": 4, "datetime": 4, "url": 6, "other": 53}, "columns of each kind")
check_eq(kinds["time"], ["created_t", "last_modified_t", "last_updated_t", "last_image_t"], "the time columns")
check_eq(sum(len(v) for v in kinds.values()), df.shape[1], "every column in exactly one kind")
check_eq(r.columns_by_kind(["a_100g", "b", "c_tags"]), {"nutrient": ["a_100g"], "tags": ["c_tags"], "time": [],
         "datetime": [], "url": [], "other": ["b"]}, "a small example")

# 1.4 how complete each column is
fr = r.fill_rate(df)
check_eq(len(fr), df.shape[1], "one share per column")
check(fr.is_monotonic_decreasing, "highest share first")
check_eq(fr.index[0], "code", "the most complete column (first of the shares of 1)")
check_eq(round(float(fr["energy-kcal_100g"]), 4), 0.4319, "share of products giving energy in kcal")
check_eq(round(float(fr["fiber_100g"]), 4), 0.2332, "share giving fibre")
small = pd.DataFrame({"a": [1, None, 3, None], "b": [1, 2, 3, 4], "c": [None, 2, 3, 4]})
check_eq(r.fill_rate(small).to_dict(), {"b": 1.0, "c": 0.75, "a": 0.5}, "fill rates of a small table")

# 1.5 the columns of the course
sel = r.select_columns(df)
check_eq(list(sel.columns), list(r.KEEP.values()), "the short names, in order")
check_eq(len(sel), len(df), "no row lost")
raises(KeyError, r.select_columns, df.drop(columns=["fat_100g"]))

# 1.6 the core nutrition values
core = r.has_core_nutrition(df)
check(pd.api.types.is_bool_dtype(core), "a boolean Series")
check_eq(int(core.sum()), 11180, "products with energy, fat, carbohydrates and protein")

# 1.7 brands
tb = r.top_brands(df, 3)
check_eq(tb.to_dict(), {"Britannia": 380, "Amul": 358, "Parle": 219}, "the three largest brands")

# 1.8 searching names
check_eq(len(r.find_products(df, "parle-g")), 21, "products named Parle-G, in any case")
check_eq(len(r.find_products(df, "BISCUIT")), 231, "names with biscuit")
check_eq(len(r.find_products(df, "(")), int(df["product_name"].str.contains("(", regex=False, na=False).sum()),
         "a ( is searched for as a character, not as a regular expression")

# 1.9 one product by barcode
p = r.product_by_code(df, "8901719101038")
check_eq(p["product_name"], "Parle - G", "the product of barcode 8901719101038")
raises(KeyError, r.product_by_code, df, "0000000000000")

report("test_reading")
