"""Tests of relations.py (Session 15). Run: make test (or python3 test_relations.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import relations as R  # noqa: E402

p = labdata.load_release()

# 15.1 and 15.2
x = pd.Series([1.0, 2, 3, 4, 5, np.nan])
check(abs(R.pearson(x, 2 * x + 1) - 1) < 1e-12, "a straight line: r = 1")
check(abs(R.pearson(x, -x) + 1) < 1e-12, "falling: r = -1")
check(abs(R.pearson(p["fat"], p["energy_kcal"]) - p["fat"].corr(p["energy_kcal"])) < 1e-12, "as pandas computes it")
check(abs(R.spearman(x, x ** 3) - 1) < 1e-12, "a curve that always rises: rho = 1")
check(R.pearson(x, x ** 3) < 0.99, "but r < 1")
check(abs(R.spearman(p["salt"], p["sugars"]) - p["salt"].corr(p["sugars"], method="spearman")) < 1e-12,
      "Spearman as pandas computes it")

# 15.3
fig = R.energy_scatter(p)
ax = fc.axes(fig)[0]
check_eq(fc.point_count(ax), 10600, "one point per product")
check_eq(fc.line_data(ax)[0][0].tolist(), [0.0, 900.0], "the line from 0 to 900")
check_eq(ax.get_aspect(), 1.0, "equal scales")
check_eq(fc.labels(ax)[1], "energy on the label (kcal)", "the y label")

# 15.4
fig = R.overplotting(p, "carbohydrates", "sugars")
axs = fc.axes(fig)
check_eq([a.get_title() for a in axs], ["opaque", "transparent", "hexagonal bins"], "three panels")
check_eq(axs[1].collections[0].get_alpha(), 0.05, "transparent points")
check(axs[0].get_shared_x_axes().joined(axs[0], axs[2]), "shared axes")

# 15.5
fig, corr = R.corr_heatmap(p, ["energy_kcal", "fat", "carbohydrates", "sugars", "protein", "salt"])
check_eq(corr.shape, (6, 6), "a 6 x 6 matrix")
check(np.allclose(np.diag(corr), 1), "ones on the diagonal")
check_eq(round(float(corr.loc["carbohydrates", "sugars"]), 2), 0.43, "carbohydrates and sugars")
check_eq(len(fc.texts(fc.axes(fig)[0])), 36, "every cell annotated")

# 15.6
fig = R.pair_grid(p, ["fat", "carbohydrates", "protein"], "food_group", ["Salty snacks", "Sugary snacks",
                                                                     "Beverages"], n=300)
check(len(fig.axes) >= 6, "a grid of Axes (the lower triangle with its diagonal)")
report("test_relations")
