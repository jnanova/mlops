"""Tests of perception.py (Session 19). Run: make test (or python3 test_perception.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import perception as E  # noqa: E402

p = labdata.load_release()
shares = pd.Series({"a": 0.5, "b": 0.3, "c": 0.2})

# 19.1
fig = E.pie_and_bar(shares)
a1, a2 = fc.axes(fig)
check_eq(len([w for w in a1.patches]), 3, "three wedges")
check_eq(fc.bar_heights(a2), [0.2, 0.3, 0.5], "bars sorted, largest at the top")
check_eq(fc.texts(a2), [" 20%", " 30%", " 50%"], "values at the bars")

# 19.2
fig = E.dot_chart(pd.Series({"x": 2.0, "y": 5.0, "z": 1.0}), "value")
ax = fc.axes(fig)[0]
check_eq([t.get_text() for t in ax.get_yticklabels()], ["z", "x", "y"], "sorted, largest at the top")
check_eq(fc.point_count(ax), 3, "three dots")

# 19.3
x = np.arange(5.0)
check(abs(E.bank_aspect(x, 2 * x) - 1.0) < 1e-12, "a straight line is banked by a square")
check(abs(E.bank_aspect(x, np.array([0, 1, 0, 1, 0.0])) - 0.25) < 1e-12, "a zigzag: range 1 / (4 x 1)")
check(abs(E.bank_aspect([0, 0, 1, 2], [0, 5, 6, 7]) - 7 / 2) < 1e-12, "a vertical segment is skipped")

# 19.4
fig = E.banked_pair(x, np.array([0, 1, 0, 1, 0.0]), "y")
b1, b2 = fc.axes(fig)
check_eq((b1.get_box_aspect(), b2.get_box_aspect()), (1.0, 0.25), "the two shapes")
check_eq((b1.get_title(), b2.get_title()), ("square", "banked to 45 degrees"), "titles")

# 19.5
t = pd.DataFrame({"India": [26.0, 5.0], "world": [28.6, 3.0]}, index=["Biscuits", "Bread"])
fig = E.slope_chart(t, "India", "world")
ax = fc.axes(fig)[0]
check_eq(len(ax.lines), 2, "one line per row")
check_eq(fc.line_data(ax)[0][1].tolist(), [26.0, 28.6], "from India to world")
check_eq([tk.get_text() for tk in ax.get_xticklabels()], ["India", "world"], "the two ends")

# 19.6
fig = E.better_chart(p)
ax = fc.axes(fig)[0]
h = fc.bar_heights(ax)
check(h == sorted(h), "sorted, largest at the top")
check(ax.get_legend() is None, "no legend")
check_eq(fc.bar_labels(ax)[-1], "Fruits and vegetables", "the largest")
check(len(ax.get_title()) > 20 and ax.get_xlabel().endswith("(g per 100 g)"), "a finding as the title, and units")
report("test_perception")
