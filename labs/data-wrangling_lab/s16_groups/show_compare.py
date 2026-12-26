"""show_compare.py (Session 16): comparing food groups. Saves out/dot_interval.png, out/small_multiples.png,
out/nova_stacked.png and out/strip_salt.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
import compare as C  # noqa: E402

p = labdata.load_release()
st = C.group_stats(p, "salt", "food_subgroup", 40)
print("salt by subgroup (at least 40 values):")
print(st.round(2).tail(6).to_string())
fig = C.dot_interval(st, "salt (g per 100 g): median and middle half")
fig.axes[0].set_title("Salt by subgroup: pickles (in 'Salty and fatty products') lead")
fig.axes[0].grid(axis="y", visible=False)
print("saved", labplot.save(fig, "dot_interval"))
groups = ["Beverages", "Milk and dairy products", "Cereals and potatoes", "Sugary snacks", "Fruits and vegetables"]
fig = C.small_multiples(p, "sugars", "food_group", groups, np.arange(0, 101, 2.5))
fig.axes[-1].set_xlabel("sugars (g per 100 g)")
fig.suptitle("Sugars in five food groups, on one scale")
print("saved", labplot.save(fig, "small_multiples"))
t = pd.crosstab(p["food_group"], p["nova_group"], normalize="index").sort_values(4)
fig = C.stacked_shares(t, ["#009E73", "#56B4E9", "#E69F00", "#D55E00"])
fig.axes[0].set_xlabel("share of the group's products with a known NOVA group")
print("saved", labplot.save(fig, "nova_stacked"))
fig = C.jitter_strip(p, "salt", "food_group", ["Beverages", "Sugary snacks", "Cereals and potatoes", "Salty snacks"])
ax = fig.axes[0]
ax.set_ylim(0, 6)
ax.set_ylabel("salt (g per 100 g)")
ax.set_title("Every product a point (salt above 6 g not shown)")
print("saved", labplot.save(fig, "strip_salt"))
