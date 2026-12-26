"""show_types.py (Session 2): what convert.py does to the export. Prints the types before and after, the units
found, the energy sources and some brand keys; saves out/pack_sizes.png."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s01_reading")]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import convert as c  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402
import reading  # noqa: E402

raw = reading.read_raw(labdata.raw_path("india_raw.tsv.gz"))
sel = reading.select_columns(raw)
conv = c.convert(sel)
mb = lambda d: d.memory_usage(deep=True).sum() / 1e6  # noqa: E731
print("selected: %d columns, %.1f MB; converted: %d columns, %.1f MB"
      % (sel.shape[1], mb(sel), conv.shape[1], mb(conv)))
print("types after convert:", ", ".join("%s %d" % kv for kv in conv.dtypes.astype(str).value_counts().items()))

ex = sel["quantity"].isin(["1 Kg", "2 x 200 ml", "१५g", "Net Weight: 150g", "4 Biscuits and 48g"])
print("\npack sizes, as written and as parsed:")
print(pd.concat([sel.loc[ex, "quantity"], conv.loc[ex, ["quantity_value", "quantity_unit"]]], axis=1)
      .drop_duplicates("quantity").to_string(index=False))
print("\nunits:", conv["quantity_unit"].value_counts(dropna=False).to_dict())
print("energy given in:", conv["energy_source"].value_counts(dropna=False).to_dict(),
      "| kJ and kcal disagree:", int(conv["energy_mismatch"].sum()))
print("\nspellings of one brand key:")
yb = conv.loc[conv["brand_key"] == "yogabar", "brand"].value_counts()
print(yb.to_string())
print("\nbrands as written: %d; brand keys: %d" % (conv["brand"].nunique(), conv["brand_key"].nunique()))

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, ax = plt.subplots(figsize=(7, 3.8))
bins = np.logspace(0, 4.5, 46)
for unit, col in (("g", labplot.PALETTE[0]), ("ml", labplot.PALETTE[1])):
    v = conv.loc[conv["quantity_unit"] == unit, "quantity_value"]
    ax.hist(v, bins=bins, alpha=0.75, color=col, label="%s (%d packs)" % (unit, len(v)))
ax.set_xscale("log")
ax.set_xlabel("pack size (g or ml, log scale)")
ax.set_ylabel("products")
ax.set_title("Pack sizes cluster at round numbers: 100, 200, 500, 1000")
ax.legend()
print("\nsaved", labplot.save(fig, "pack_sizes"))
