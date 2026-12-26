"""first_look.py (Session 1): a first look at the export, with the functions of reading.py.
Prints what the export holds and saves out/fill_rate.png, the share of products that give each nutrient."""
import os
import sys
import warnings

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import reading as r  # noqa: E402

RAW = labdata.raw_path("india_raw.tsv.gz")

# what goes wrong without dtype={"code": str}
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    naive = pd.read_csv(RAW, sep="\t", nrows=5)
print("read without telling pandas the type of code:", naive["code"].dtype, "->", naive["code"].tolist()[:2])

df = r.read_raw(RAW)
print("read_raw: %d rows, %d columns, %.0f MB in memory" % (df.shape + (df.memory_usage(deep=True).sum() / 1e6,)))
print("data lines of the file:", r.count_lines(RAW))
print("barcodes:", df["code"].tolist()[:2], "... (%d start with 0, %.0f%% with 890, the prefix of GS1 India)"
      % (df["code"].str.startswith("0").sum(), 100 * df["code"].str.startswith("890").mean()))
print("dtypes:", ", ".join("%s %d" % (str(k), v) for k, v in df.dtypes.astype(str).value_counts().items()))
print("columns by kind:", {k: len(v) for k, v in r.columns_by_kind(df.columns).items()})

sel = r.select_columns(df)
print("\nthe course's columns, first rows:")
with pd.option_context("display.width", 110, "display.max_columns", 6, "display.max_colwidth", 22):
    print(sel[["code", "product_name", "brands", "quantity", "energy_kcal_raw", "fat"]].head(5).to_string())

core = r.has_core_nutrition(df)
print("\nproducts with energy, fat, carbohydrates and protein: %d of %d (%.1f%%)"
      % (core.sum(), len(df), 100 * core.mean()))
print("\nthe five largest brands:")
print(r.top_brands(df, 5).to_string())

# figure: fill rate of the 20 most complete nutrient columns
nut = r.columns_by_kind(df.columns)["nutrient"]
fr = r.fill_rate(df[nut]).head(20)[::-1]
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, ax = plt.subplots(figsize=(7, 5.2))
kept = [c in r.KEEP for c in fr.index]
ax.barh(fr.index, 100 * fr.to_numpy(), color=[labplot.PALETTE[0] if k else "#B0B0B0" for k in kept])
ax.set_xlabel("products that give the value (%)")
ax.set_title("How complete are the nutrient columns? (%d products)" % len(df))
ax.set_xlim(0, 100)
ax.grid(axis="y", visible=False)
for y, v in enumerate(100 * fr.to_numpy()):
    ax.text(v + 1, y, "%.0f" % v, va="center", fontsize=8)
ax.text(99, 0.3, "blue: kept by the course", ha="right", color=labplot.PALETTE[0], fontsize=9)
print("\nsaved", labplot.save(fig, "fill_rate"))
