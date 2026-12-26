"""show_quality.py (Session 3): the rules broken, the duplicates and the missing values of the products that give
the core values. Saves out/rules.png (sugars against carbohydrates, with the products that break a rule) and
out/missing.png (which values are missing, product by product)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s01_reading"),
                os.path.join(HERE, "..", "s02_types")]
import pandas as pd  # noqa: E402

import convert  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402
import quality as q  # noqa: E402
import reading  # noqa: E402

conv = convert.convert(reading.select_columns(reading.read_raw(labdata.raw_path("india_raw.tsv.gz"))))
core = conv[conv[q.CORE].notna().all(axis=1)]
flags = q.apply_rules(core)
print("products with the core values: %d" % len(core))
print("rules broken:", flags.sum().to_dict(), "| products breaking any: %d" % flags.any(axis=1).sum())
print("\nthe worst values of the rule 'range':")
bad = core.loc[flags["range"], ["product_name"] + q.NUTRIENTS]
worst = bad[q.NUTRIENTS].max(axis=1).sort_values(ascending=False).head(4).index
with pd.option_context("display.width", 120, "display.max_colwidth", 28, "display.precision", 1):
    print(bad.loc[worst, ["product_name", "fat", "carbohydrates", "sugars", "salt"]].to_string(
        float_format=lambda v: "%.1f" % v))
print("\nbarcodes with a wrong check digit: %d" % (~core["code"].map(q.gtin_valid)).sum())
print("possible duplicates: %d products" % q.duplicate_flags(core).sum())
print("\nmissing values:")
print(q.missing_report(core, q.NUTRIENTS).round(3).to_string())

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
above = core["sugars"] > core["carbohydrates"] + q.TOL       # the part of rule "parts" that this plot can show
ok = core[~above]
br = core[above]
fig, ax = plt.subplots(figsize=(6.2, 5))
ax.scatter(ok["carbohydrates"], ok["sugars"], s=6, alpha=0.25, color=labplot.PALETTE[0],
           label="sugars within carbohydrates")
ax.scatter(br["carbohydrates"], br["sugars"].clip(upper=100), s=14, color=labplot.PALETTE[3],
           label="sugars > carbohydrates + 0.5 g (%d)" % len(br))
ax.plot([0, 100], [0, 100], color="black", lw=1)
ax.text(62, 70, "sugars = carbohydrates", rotation=39, fontsize=9)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.set_xlabel("carbohydrates (g per 100 g)")
ax.set_ylabel("sugars (g per 100 g)")
ax.set_title("Sugars are part of the carbohydrates: no point may lie above the line")
ax.legend(loc="upper left")
print("\nsaved", labplot.save(fig, "rules"))

cols = ["sugars", "salt", "saturated_fat", "added_sugars", "fibre", "trans_fat"]
m = core[cols].isna()
order = m.astype(int).astype(str).agg("".join, axis=1).sort_values(kind="stable").index
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.imshow(m.loc[order].to_numpy().T, aspect="auto", cmap="Greys", interpolation="nearest")
ax.set_yticks(range(len(cols)), cols)
ax.set_xlabel("products (%d), sorted by which values they miss" % len(core))
ax.set_title("Missing values (black): fibre and trans fat are missing most, often together")
ax.grid(False)
print("saved", labplot.save(fig, "missing"))
