"""Tests of review3.py (Session 29). Run: make test (or python3 test_review3.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "s23_uncertainty"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import review3 as R  # noqa: E402
import uncertainty  # noqa: E402

p = labdata.load_release()

# 29.1
toy = pd.DataFrame({"quantity_unit": ["g", "ml", None, "ml"], "fat": [18.0, 9.0, 17.5, np.nan],
                    "saturated_fat": [5.0, 2.6, 0.0, 1.0], "sugars": [23.0, 11.0, 0.0, 12.0],
                    "salt": [1.6, 0.8, 1.5, 0.1]}, index=[10, 11, 12, 13])
f = R.high_in(toy)
check_eq(list(f.columns), ["fat", "saturated_fat", "sugars", "salt"], "columns")
check_eq(list(f.index), [10, 11, 12, 13], "index kept")
check_eq(f.loc[10].tolist(), [True, False, True, True], "a food: above, at, above, above")
check_eq(f.loc[11].tolist(), [True, True, False, True], "a drink: the drink thresholds")
check_eq(f.loc[12].tolist(), [False, False, False, False], "unit unknown: a food; at the threshold is not high")
check(pd.isna(f.loc[13, "fat"]) and f.loc[13, "sugars"], "missing stays missing")
check(all(str(t) == "boolean" for t in f.dtypes), "nullable booleans")
fp = R.high_in(p)
check_eq(int(fp.notna().all(axis=1).sum()), 8082, "products with all four known")

# 29.2
G = ["Beverages", "Salty snacks", "Sugary snacks"]
s = R.high_count_shares(p, fp, G)
check_eq(list(s.columns), [0, 1, 2, 3, 4, "n"], "columns")
check_eq(list(s.index), G, "rows in order")
check(np.allclose(s[[0, 1, 2, 3, 4]].sum(axis=1), 1.0), "rows add up to 1")
check_eq(int(s.loc["Salty snacks", "n"]), 404, "salty snacks with all four known")
check(s.loc["Beverages", 0] > 0.6, "most drinks are high in nothing")

# 29.3
fig = R.high_count_chart(s, "How many 'high' nutrients?")
ax = fc.axes(fig)[0]
check_eq(len(ax.patches), 15, "five segments per bar")
check_eq(ax.get_legend().get_title().get_text(), "high in how many of fat, saturates, sugars, salt", "legend title")
check(ax.yaxis_inverted(), "first row at the top")
check_eq(uncertainty.chart_lint(fig), [], "passes the checklist")

report("test_review3")
