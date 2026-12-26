"""show_release.py (Session 4): the joins and the reshaping of release.py, step by step. Saves out/groups.png,
the products of each food group in Release 1."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import release as R  # noqa: E402

tax = json.load(open(labdata.raw_path("food_groups.json"), encoding="utf-8"))
print("the name of en:fish-meat-eggs in the file:", repr(tax["en:fish-meat-eggs"]["name"]["en"]))
t = R.taxonomy_table(tax)
print("taxonomy: %d tags, %d top-level groups" % (len(t), t["parent"].isna().sum()))

raw = R.reading.read_raw(labdata.raw_path("india_raw.tsv.gz"))
products, rejects = R.build_release(raw, tax)
kept = R.quality.quality(R.convert.convert(R.reading.select_columns(raw)))[0]
print("\nwhere the export's group names (pnns1) and the taxonomy's names differ:")
print(R.name_mismatches(R.add_food_groups(kept, tax)).to_string(index=False))

long = R.nutrients_long(products)
print("\nlong form: %d rows (%d products x %d nutrients = %d cells, of which %d are given)"
      % (len(long), len(products), len(R.NUTRIENTS), len(products) * len(R.NUTRIENTS), len(long)))
print(long.head(3).to_string(index=False))
summary = R.nutrient_summary(long)
with pd.option_context("display.width", 120):
    print("\n" + summary.to_string(float_format=lambda v: "%.1f" % v))
w = R.wide_again(long, products["code"])
print("\nwide again equals the release's nutrients:", w.reset_index(drop=True).equals(products[R.NUTRIENTS]))
print("Release 1: %d products, %d columns; rejected: %d products" % (products.shape + (rejects["code"].nunique(),)))

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
counts = products["food_group"].value_counts(dropna=False)
counts.index = counts.index.astype(object).where(counts.index.notna(), "(no food group)")
counts = counts.sort_values()
fig, ax = plt.subplots(figsize=(7, 4.2))
colours = [labplot.GROUP_COLOURS.get(g, "#B0B0B0") for g in counts.index]
ax.barh(counts.index, counts.to_numpy(), color=colours)
for y, v in enumerate(counts.to_numpy()):
    ax.text(v + 40, y, "{:,}".format(v), va="center", fontsize=8)
ax.set_xlabel("products in Release 1")
ax.set_title("Release 1: %s products; half have no food group yet" % "{:,}".format(len(products)))
ax.grid(axis="y", visible=False)
print("saved", labplot.save(fig, "groups"))
