"""show_ingredients.py (Session 7): from lists of ingredients to a long table. Saves out/top_ingredients.png and
out/palm_by_group.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import ingredients as I  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402

p = labdata.load_release()
one = p.loc[p["product_name"] == "Parle-G Original Gluco Biscuits", "ingredients_text"].dropna().iloc[0]
print("one list, as entered:\n ", one[:260], "...")
items = I.split_top(I.normalise(pd.Series([one])).iloc[0])
print("its items (%d):" % len(items))
for it in items[:6]:
    print("   %-58s -> %s" % (it[:58], I.canonical(I.base_name(pd.Series([it]))).iloc[0]))
L = I.ingredients_long(p)
print("\nlong table: %d rows for %d products; %d different ingredient names" %
      (len(L), L["code"].nunique(), L["ingredient"].nunique()))
print("items that give a percentage: %.0f%%" % (100 * L["percent"].notna().mean()))
print("\nthe first ingredient of the lists:")
print(L.loc[L["rank"] == 1, "ingredient"].value_counts().head(8).to_string())

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
top = L["ingredient"].value_counts().head(20)[::-1]
share = 100 * top / L["code"].nunique()
fig, ax = plt.subplots(figsize=(7, 5.4))
ax.barh(top.index, share.to_numpy(), color=labplot.PALETTE[0])
for y, v in enumerate(share.to_numpy()):
    ax.text(v + 0.4, y, "%.0f%%" % v, va="center", fontsize=8)
ax.set_xlabel("share of the %s products with a list of ingredients (%%)" % "{:,}".format(L["code"].nunique()))
ax.set_title("The 20 commonest ingredients: sugar is in more than a third of the lists")
ax.grid(axis="y", visible=False)
print("\nsaved", labplot.save(fig, "top_ingredients"))

has = p["ingredients_text"].notna() & p["food_group"].notna()
palm = I.mentions(p[has], r"\bpalm")
by = (100 * palm.groupby(p.loc[has, "food_group"], observed=True).mean()).sort_values()
n = p[has].groupby("food_group", observed=True).size()
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(by.index, by.to_numpy(), color=[labplot.GROUP_COLOURS.get(g, "#999") for g in by.index])
for y, (g, v) in enumerate(by.items()):
    ax.text(v + 0.5, y, "%.0f%% of %d" % (v, n[g]), va="center", fontsize=8)
ax.set_xlabel("lists that mention palm oil or palmolein (%)")
ax.set_title("Palm oil is in about a third of snacks and composite foods")
ax.grid(axis="y", visible=False)
print("saved", labplot.save(fig, "palm_by_group"))
