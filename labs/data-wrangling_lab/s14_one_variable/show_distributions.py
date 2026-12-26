"""show_distributions.py (Session 14): the distributions of sugars and salt. Saves out/bins.png, out/kde.png,
out/ecdf_salt.png and out/box_violin.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
import distributions as D  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

p = labdata.load_release()
print(pd.DataFrame({c: D.robust_summary(p[c]) for c in ("energy_kcal", "sugars", "salt", "protein")})
      .round(2).to_string())
print("\nFreedman-Diaconis: sugars, width %.2f g, %d bins; Silverman's bandwidth for energy: %.1f kcal"
      % (D.fd_width(p["sugars"]), D.fd_bins(p["sugars"]), D.silverman(p["energy_kcal"])))
fig = D.bins_compared(p["sugars"], "sugars (g per 100 g)")
print("saved", labplot.save(fig, "bins"))

grid = np.linspace(0, 950, 400)
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.hist(p["energy_kcal"], bins=np.arange(0, 926, 25), density=True, color="#DDDDDD", label="histogram")
for bw, col in ((5, labplot.PALETTE[3]), (D.silverman(p["energy_kcal"]), labplot.PALETTE[0]), (80, labplot.PALETTE[2])):
    ax.plot(grid, D.kde(p["energy_kcal"], grid, bw), color=col, lw=1.6, label="bandwidth %.0f kcal" % bw)
ax.set_xlabel("energy (kcal per 100 g)")
ax.set_ylabel("density")
ax.set_title("A kernel density estimate depends on its bandwidth")
ax.legend()
print("saved", labplot.save(fig, "kde"))

groups = ["Salty snacks", "Cereals and potatoes", "Sugary snacks", "Milk and dairy products"]
fig = D.ecdf_by_group(p, "salt", groups)
ax = fig.axes[0]
ax.set_xlim(0, 4)
ax.set_xlabel("salt (g per 100 g)")
ax.axvline(1.5, color="black", ls=":", lw=1)
ax.set_title("ECDFs of salt: read off the share of products below any value")
print("saved", labplot.save(fig, "ecdf_salt"))

fig = D.box_and_violin(p, "sugars", "food_group", ["Beverages", "Milk and dairy products", "Cereals and potatoes",
                                                   "Sugary snacks", "Fruits and vegetables"])
fig.axes[0].set_ylabel("sugars (g per 100 g)")
print("saved", labplot.save(fig, "box_violin"))
