"""show_groups.py (Session 5): the summaries of groups.py on Release 1. Saves out/sugars_by_subgroup.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import groups as g  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402

p = labdata.load_release()
fmt = lambda v: "%.2f" % v  # noqa: E731
with pd.option_context("display.width", 120):
    print(g.group_profile(p).to_string(float_format=fmt))
    print("\nbrands with at least 90 products:")
    print(g.big_brands(p, 90).to_string(float_format=fmt))
    w = g.within_group(p, "sugars")
    biscuits = p.loc[p["food_subgroup"] == "Biscuits and cakes", ["product_name", "brand", "sugars"]].join(w)
    print("\nbiscuits and cakes, against the median of their subgroup (%.1f g):"
          % p.loc[p["food_subgroup"] == "Biscuits and cakes", "sugars"].median())
    print(biscuits.dropna().sort_values("pct").iloc[[0, 1, len(biscuits.dropna()) // 2, -2, -1]]
          .to_string(float_format=fmt))

# figure: median and quartiles of sugars in the 18 largest subgroups
sub = p.dropna(subset=["food_subgroup", "sugars"])
stats = sub.groupby("food_subgroup", observed=True).agg(
    n=("sugars", "size"), q1=("sugars", lambda s: s.quantile(0.25)), med=("sugars", "median"),
    q3=("sugars", lambda s: s.quantile(0.75)),
    group=("food_group", lambda s: s.mode().iloc[0]))
stats = stats[stats["n"] >= 40].sort_values("med")
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, ax = plt.subplots(figsize=(7.2, 5.6))
y = range(len(stats))
cols = [labplot.GROUP_COLOURS.get(str(gr), "#777777") for gr in stats["group"]]
ax.hlines(y, stats["q1"], stats["q3"], color=cols, lw=3, alpha=0.5)
ax.scatter(stats["med"], y, color=cols, s=36, zorder=3)
ax.set_yticks(list(y), ["%s (%d)" % (i, n) for i, n in zip(stats.index, stats["n"])])
ax.set_xlabel("sugars (g per 100 g): median (dot) and middle half of the products (bar)")
ax.set_title("Sugars by subgroup: the middle half often spans 20 g or more")
ax.grid(axis="y", visible=False)
for gr in dict.fromkeys(stats["group"]):
    ax.scatter([], [], color=labplot.GROUP_COLOURS.get(str(gr), "#777777"), label=str(gr))
ax.legend(loc="lower right", fontsize=8, title="food group", title_fontsize=8)
print("\nsaved", labplot.save(fig, "sugars_by_subgroup"))
