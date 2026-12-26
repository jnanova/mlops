"""show_relations.py (Session 15): two nutrients at a time. Saves out/energy_scatter.png, out/overplotting.png,
out/corr_heatmap.png and out/pairs.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))

import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
import relations as R  # noqa: E402

p = labdata.load_release()
diff = p["energy_kcal"] - R.atwater(p)
print("label energy against computed energy: r = %.3f; median difference %.1f kcal; |difference| > 50 kcal: %d"
      % (R.pearson(R.atwater(p), p["energy_kcal"]), diff.median(), (diff.abs() > 50).sum()))
for a, b in (("fat", "energy_kcal"), ("carbohydrates", "sugars"), ("salt", "sugars"), ("protein", "fat")):
    print("  %-14s %-12s Pearson %6.3f   Spearman %6.3f" % (a, b, R.pearson(p[a], p[b]), R.spearman(p[a], p[b])))
fig = R.energy_scatter(p)
ax = fig.axes[0]
ax.set_title("Labels follow 9-4-4 almost exactly; the points\noff the line are errors worth a look")
print("saved", labplot.save(fig, "energy_scatter"))
fig = R.overplotting(p, "carbohydrates", "sugars")
print("saved", labplot.save(fig, "overplotting"))
fig, corr = R.corr_heatmap(p, ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "fibre",
                               "protein", "salt"])
fig.axes[0].set_title("Spearman correlations of eight nutrients")
print("saved", labplot.save(fig, "corr_heatmap"))
fig = R.pair_grid(p, ["fat", "carbohydrates", "protein"], "food_group",
                  ["Salty snacks", "Sugary snacks", "Beverages", "Milk and dairy products"], n=1500)
print("saved", labplot.save(fig, "pairs"))
