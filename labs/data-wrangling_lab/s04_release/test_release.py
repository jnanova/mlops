"""Tests of release.py (Session 4). Run: make test (or python3 test_release.py)."""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, raises, report  # noqa: E402
import release as R  # noqa: E402

tax = json.load(open(labdata.raw_path("food_groups.json"), encoding="utf-8"))

# 4.1 the taxonomy
t = R.taxonomy_table(tax)
check_eq(list(t.columns), ["tag", "name", "parent"], "the columns of the taxonomy table")
check_eq(len(t), 91, "entries of the taxonomy")
check(t["tag"].is_monotonic_increasing and t["tag"].is_unique, "sorted by tag, each tag once")
row = t.set_index("tag").loc["en:fish-meat-eggs"]
check_eq(row["name"], "Fish, Meat, Eggs", "the low quotation marks made commas")
check(pd.isna(row["parent"]), "a top-level group has no parent")
check_eq(t.set_index("tag").loc["en:biscuits-and-cakes", "parent"], "en:sugary-snacks", "a parent")

# 4.2 the tags
g = R.group_tags(pd.Series(["en:sugary-snacks,en:biscuits-and-cakes", "en:beverages", None,
                            "en:fats-and-sauces,en:dressings-and-sauces,en:dressings"], index=[5, 6, 7, 8]))
check_eq(list(g.index), [5, 6, 7, 8], "the index kept")
check_eq(g["group_tag"].tolist()[:2] + g["group_tag"].tolist()[3:], ["en:sugary-snacks", "en:beverages",
                                                                     "en:fats-and-sauces"], "group tags")
check(pd.isna(g.loc[6, "subgroup_tag"]) and pd.isna(g.loc[7, "group_tag"]), "missing where there is no tag")
check_eq(g.loc[8, "subgroup_tag"], "en:dressings-and-sauces", "the second of three tags")

# 4.3 the join
toy = pd.DataFrame({"code": ["1", "2", "3"], "food_groups_tags": ["en:sugary-snacks,en:biscuits-and-cakes",
                                                                  "en:no-such-group", None]}, index=[10, 20, 30])
j = R.add_food_groups(toy, tax)
check_eq(list(j.index), [10, 20, 30], "every row kept, with its index")
check_eq(j.loc[10, ["food_group", "food_subgroup"]].tolist(), ["Sugary snacks", "Biscuits and cakes"], "names")
check(j.loc[[20, 30], "food_group"].isna().all(), "unknown or missing tags give missing names")

raw = R.reading.read_raw(labdata.raw_path("india_raw.tsv.gz"))
products, rejects = R.build_release(raw, tax)

# 4.4 the names that differ
both = R.quality.quality(R.convert.convert(R.reading.select_columns(raw)))[0]
mm = R.name_mismatches(R.add_food_groups(both, tax))
check_eq(mm.iloc[0].tolist(), ["Fat and sauces", "Fats and sauces", 398], "the largest difference")
check_eq(len(mm), 7, "pairs of names that differ")

# 4.5 to 4.7 long and wide
long = R.nutrients_long(products)
check_eq(list(long.columns), ["code", "nutrient", "value"], "the long columns")
check_eq(len(long), int(products[R.NUTRIENTS].notna().sum().sum()), "one row per value given")
check_eq(long["nutrient"].iloc[0], "energy_kcal", "energy first")
s = R.nutrient_summary(long)
check_eq(list(s.index), R.NUTRIENTS, "one row per nutrient, in order")
check_eq(list(s.columns), ["label", "unit", "required", "n", "median", "max"], "the summary's columns")
check_eq(s.loc["fibre", ["required", "n"]].tolist(), ["no", 5689], "fibre: not required, and given for 5689")
check_eq(float(s.loc["energy_kcal", "median"]), 374.0, "median energy")
raises(Exception, R.nutrient_summary, long, pd.concat([R.NUTRIENT_META, R.NUTRIENT_META.head(1)]))
w = R.wide_again(long, products["code"])
check_eq(list(w.columns), R.NUTRIENTS, "the wide columns")
check(w.reset_index(drop=True).equals(products[R.NUTRIENTS]), "melt and pivot give back the same table")
w2 = R.wide_again(long[long["code"] != products["code"].iloc[0]], products["code"])
check(w2.iloc[0].isna().all() and len(w2) == len(products), "a code without values keeps its row")

# 4.8 the release
check_eq(products.shape, (10600, 34), "Release 1: products and columns")
check_eq(list(products.columns), R.RELEASE_COLUMNS, "the columns of the data dictionary")
check(products["code"].is_monotonic_increasing and products["code"].is_unique, "sorted by code, unique")
check_eq(list(products.index[:3]), [0, 1, 2], "a new index")
check_eq(int(products["food_group"].notna().sum()), 5076, "products with a food group")
check_eq(rejects["code"].nunique(), 596, "products rejected")

# 4.9 the files
with tempfile.TemporaryDirectory() as d:
    paths = R.write_release(products, rejects, s, os.path.join(d, "rel"))
    check_eq([os.path.basename(p) for p in paths], ["products_r1.parquet", "products_r1.csv.gz", "rejects_r1.csv",
                                                     "DATA_DICTIONARY_r1.md"], "the files written")
    back = pd.read_parquet(paths[0])
    check(back.drop(columns=["created", "last_modified"]).equals(products.drop(columns=["created", "last_modified"])),
          "the Parquet file gives back the table (types and all)")
    csv = pd.read_csv(paths[1])
    check(not pd.api.types.is_string_dtype(csv["code"]), "read back without dtype, the CSV loses the text barcodes")
report("test_release")
