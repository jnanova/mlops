"""show_perception.py (Session 19): the same numbers drawn in different ways. Saves out/pie_bar.png,
out/dot_chart.png, out/banking.png, out/slope.png, out/bad_chart.png and out/better_chart.png."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s10_time"),
                os.path.join(HERE, "..", "s09_combine")]

import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
import pandas as pd  # noqa: E402
import perception as E  # noqa: E402
import timeline  # noqa: E402

p = labdata.load_release()
shares = p["food_group"].value_counts(normalize=True)
small = shares < 0.05          # the groups of under 5%: one slice, so that the labels can be read
shares = pd.concat([shares[~small], pd.Series({"%d small groups" % small.sum(): shares[small].sum()})])
fig = E.pie_and_bar(shares)
fig.suptitle("Shares of the food groups: which is larger, Beverages or Milk and dairy products?")
print("saved", labplot.save(fig, "pie_bar"))
med = p.groupby("food_subgroup", observed=True)["salt"].median()
n = p.groupby("food_subgroup", observed=True)["salt"].count()
fig = E.dot_chart(med[n >= 40], "median salt (g per 100 g)")
fig.axes[0].set_title("Median salt by subgroup (40 products or more)")
print("saved", labplot.save(fig, "dot_chart"))
m = timeline.added_per_month(p)
m = m[m.index >= "2022-01-01"]
x = (m.index.year - 2022) * 12 + m.index.month - 1
print("bank to 45 degrees: aspect ratio %.3f for the monthly additions since 2022" % E.bank_aspect(x, m.to_numpy()))
fig = E.banked_pair(x, m.to_numpy(), "products added")
fig.axes[1].set_xlabel("months since January 2022")
print("saved", labplot.save(fig, "banking"))
import combine  # noqa: E402
both = combine.stack_markets(p, combine.world_products())
cm = combine.compare_markets(both, "sugars", 30)
big = cm[(cm["difference"].abs() >= 2.5) & (cm.index != "Fruits")]       # a slope chart needs few lines
fig = E.slope_chart(big[["India", "world"]], "India", "world")
fig.axes[0].set_title("Median sugars (g per 100 g), subgroups that differ\nby 2.5 g or more (Fruits left out)")
print("saved", labplot.save(fig, "slope"))
fig = E.bad_chart(p)
print("saved", labplot.save(fig, "bad_chart"))
fig = E.better_chart(p)
print("saved", labplot.save(fig, "better_chart"))
