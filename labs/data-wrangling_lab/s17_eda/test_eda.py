"""Tests of eda.py (Session 17). Run: make test (or python3 test_eda.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import eda as E  # noqa: E402

p = labdata.load_release()
x = pd.Series([1.0, 2, 3, 4, 5, 6, 7, 8, 100, np.nan])

# 17.1
o = E.iqr_outliers(x)
check_eq(o.tolist(), [False] * 8 + [True, False], "only 100 is outside the fences")
check_eq(int(E.iqr_outliers(p["salt"]).sum()), 660, "salt outliers by Tukey's fences")

# 17.2
z = E.robust_z(x)
check_eq(round(float(z.iloc[4]), 6), 0.0, "the median has z = 0")
check(abs(z.iloc[8] - (100 - 5) / (1.4826 * 2)) < 1e-9, "the outlier, in units of the scaled MAD")
zz = E.robust_z(pd.Series(np.random.default_rng(1).normal(10, 2, 200000)))
check(abs(zz.std() - 1) < 0.01, "about the usual z score for normal data")

# 17.3
sh = E.energy_shares(pd.DataFrame({"fat": [10.0, 0], "carbohydrates": [20.0, 0], "protein": [5.0, 0]}))
check(np.allclose(sh.iloc[0], [90 / 190, 80 / 190, 20 / 190]), "shares of a small example")
check(sh.iloc[1].isna().all(), "no energy, no shares")
shp = E.energy_shares(p)
check(np.allclose(shp.dropna().sum(axis=1), 1), "shares sum to 1")

# 17.4
k = E.kj_typed_as_kcal(p)
check_eq(k.value_counts().to_dict(), {"kcal / 4.184": 8, "kJ in kcal": 4}, "the suspects")
check_eq(p.loc[k == "kcal / 4.184", "energy_source"].value_counts().to_dict().get("kJ", 0), 5,
         "five of them got their kcal from a kJ field that held kcal")

# 17.5
labplot.setup()
groups = ["Beverages", "Salty snacks"]
fig = E.composition_plot(p, groups, labplot.GROUP_COLOURS)
ax = fc.axes(fig)[0]
check_eq(fc.point_count(ax), int(p["food_group"].isin(groups).sum()), "one point per product of the groups")
check_eq((ax.get_xlim(), ax.get_ylim()), ((0.0, 1.0), (0.0, 1.0)), "both axes from 0 to 1")
check_eq([t.get_text() for t in ax.get_legend().get_texts()], groups, "the legend")
report("test_eda")
