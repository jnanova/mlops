"""Tests of figures.py (Session 13). Run: make test (or python3 test_figures.py)."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import figcheck as fc  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import figures as F  # noqa: E402

p = labdata.load_release()

# 13.1
fig = F.energy_hist(p)
ax, = fc.axes(fig)
check_eq(fc.labels(ax)[:2], ("energy (kcal per 100 g)", "products"), "the axis labels")
check("10600" in fc.labels(ax)[2] or "10,600" in fc.labels(ax)[2], "the title gives the number of products")
h = fc.bar_heights(ax)
check_eq(len(h), 37, "37 bins of 25 kcal")
check_eq(int(sum(h)), 10600, "every product in a bin")

# 13.2
fig = F.four_panels(p)
axs = fc.axes(fig)
check_eq(len(axs), 4, "four Axes")
check_eq([a.get_title() for a in axs], F.FOUR, "titled by column")
check_eq(fig.get_suptitle(), "Four nutrients", "the figure's title")
check(axs[0].get_shared_y_axes().joined(axs[0], axs[3]), "the y axes are shared")
check_eq([len(fc.bar_heights(a)) for a in axs], [30] * 4, "30 bins each")

# 13.3
ax = F.group_counts_bar(p)
check_eq(fc.bar_labels(ax)[-1], "Cereals and potatoes", "the largest group at the top")
check_eq(sorted(fc.bar_heights(ax))[-1], 1314, "its count")
check_eq(fc.labels(ax)[:2], ("products", ""), "labels")

# 13.4
fig = F.energy_hist(p)
ax = fc.axes(fig)[0]
n_lines = len(ax.lines)
check(F.mark_value(ax, 374, "median 374") is ax, "returns the Axes")
check_eq(len(ax.lines), n_lines + 1, "one more line")
check(np.allclose(fc.line_data(ax)[-1][0], 374), "a vertical line at 374")
check_eq(fc.texts(ax), ["median 374"], "the note")

# 13.5
with tempfile.TemporaryDirectory() as d:
    paths = F.save_formats(fig, os.path.join(d, "sub", "energy"), dpi=100)
    check_eq([os.path.basename(x) for x in paths], ["energy.png", "energy.svg", "energy.pdf"], "three files")
    check(all(os.path.getsize(x) > 1000 for x in paths), "none empty")
    w, h = Image.open(paths[0]).size
    check_eq((w, h), (700, 380), "7 x 3.8 inches at 100 dots per inch")
    check(open(paths[1], encoding="utf-8").read(200).find("<svg") >= 0 or "svg" in open(paths[1]).read(400),
          "an SVG file")
    check_eq(open(paths[2], "rb").read(5), b"%PDF-", "a PDF file")
report("test_figures")
