"""show_eda.py (Session 17): outliers, the make-up of foods, and a suspicion tested. Saves out/composition.png and
out/outliers_salt.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
import eda as E  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

p = labdata.load_release()
salt = p["salt"]
print("salt: Tukey's fences flag %d products; |robust z| > 3.5 flags %d; the largest values:"
      % (E.iqr_outliers(salt).sum(), (E.robust_z(salt).abs() > 3.5).sum()))
print(p.loc[salt.nlargest(5).index, ["product_name", "food_subgroup", "salt"]].to_string(index=False))
k = E.kj_typed_as_kcal(p)
print("\nenergy that looks like a unit slip: %s" % k.value_counts().to_dict())
cols = ["product_name", "brand", "energy_kcal", "energy_source", "fat", "carbohydrates", "protein"]
with pd.option_context("display.width", 130, "display.max_colwidth", 26):
    print(p.loc[k.notna(), cols].head(6).to_string(float_format=lambda v: "%.1f" % v))

groups = ["Beverages", "Fats and sauces", "Salty snacks", "Sugary snacks", "Milk and dairy products"]
fig = E.composition_plot(p, groups, labplot.GROUP_COLOURS)
ax = fig.axes[0]
ax.set_title("Where the energy comes from: one point per product")
ax.annotate("oils and ghee", (0.0, 1.0), xytext=(0.12, 0.93), fontsize=8, arrowprops={"arrowstyle": "-", "lw": 0.6})
ax.annotate("sugar and soft drinks", (1.0, 0.0), xytext=(0.62, 0.1), fontsize=8,
            arrowprops={"arrowstyle": "-", "lw": 0.6})
print("\nsaved", labplot.save(fig, "composition"))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 3.4))
a1.hist(salt.dropna(), bins=100, color="#0072B2")
a1.set_yscale("log")
a1.set_xlabel("salt (g per 100 g)")
a1.set_ylabel("products (log scale)")
a1.set_title("Salt: a long right tail")
z = E.robust_z(salt).dropna()
a2.hist(z.clip(-5, 40), bins=90, color="#999999")
a2.axvline(3.5, color=labplot.PALETTE[3], ls="--")
a2.set_xlabel("robust z of salt (cut at 40)")
a2.set_title("|z| > 3.5: %d products" % (z.abs() > 3.5).sum())
print("saved", labplot.save(fig, "outliers_salt"))
