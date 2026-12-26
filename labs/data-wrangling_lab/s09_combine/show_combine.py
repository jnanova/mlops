"""show_combine.py (Session 9): India and the world sample in one table. Saves out/india_vs_world.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import combine as C  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402

p = labdata.load_release()
w = C.world_products()
print("world sample, prepared like Release 1: %d products" % len(w))
plain = pd.concat([p, w])
print("plain concat: food_group is %s (the same 11 groups on both sides); food_subgroup is %s (%d against %d values)"
      % (plain["food_group"].dtype.name, plain["food_subgroup"].dtype, len(p["food_subgroup"].cat.categories),
         len(w["food_subgroup"].cat.categories)))
both = C.stack_markets(p, w)
print("stack_markets: food_subgroup is", both["food_subgroup"].dtype.name, "| nutriscore_grade ordered:",
      both["nutriscore_grade"].cat.ordered)
ing = labdata.load_release("ingredients")[["code"]].drop_duplicates()
print("\nproducts against ingredient lists:", C.join_counts(p[["code"]], ing, "code"))
print("\nbrands sold in India and elsewhere: %d; the largest:" % len(C.shared_brands(p, w)))
print(C.shared_brands(p, w).head(6).to_string(index=False))
na, nb, joined, pred = C.blowup(p[["brand_key"]], w[["brand_key"]], "brand_key")
nmiss = p["brand_key"].isna().sum() * w["brand_key"].isna().sum()
print("\njoin on brand_key: %d x %d rows -> %d rows (predicted %d); %d of them pair a missing key with a missing key"
      % (na, nb, joined, pred, nmiss))
try:
    p.merge(w, on="brand_key", validate="one_to_one")
except pd.errors.MergeError as e:
    print("with validate='one_to_one':", type(e).__name__, "-", str(e).split(";")[0])
cm = C.compare_markets(both, "sugars", 30)
print("\nmedian sugars (g per 100 g), India against the world:")
print(cm.round(1).to_string())

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, ax = plt.subplots(figsize=(7, 6))
y = range(len(cm))
ax.hlines(y, cm["world"], cm["India"], color="#BBBBBB", lw=2)
ax.scatter(cm["world"], y, color=labplot.PALETTE[0], s=30, label="world sample", zorder=3)
ax.scatter(cm["India"], y, color=labplot.PALETTE[1], s=30, label="India", zorder=3)
ax.set_yticks(list(y), cm.index)
ax.set_xlabel("median sugars (g per 100 g)")
ax.set_title("India against the world: same subgroup, different foods")
ax.legend(loc="lower right")
ax.grid(axis="y", visible=False)
print("\nsaved", labplot.save(fig, "india_vs_world"))
