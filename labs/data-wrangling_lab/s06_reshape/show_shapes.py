"""show_shapes.py (Session 6): the reshaped tables of shapes.py. Saves out/nova_heatmap.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import shapes as s  # noqa: E402

p = labdata.load_release()
with pd.option_context("display.width", 120):
    print("products by food group and Nutri-Score grade:")
    print(s.grade_counts(p).to_string())
    m = s.medians_long(p)
    print("\nmedians, stacked: %d values; the first five:" % len(m))
    print(m.head(5).to_string(float_format=lambda v: "%.2f" % v))
    print("\nSugary snacks, unstacked:")
    print(s.one_group(m, "Sugary snacks").to_string(float_format=lambda v: "%.2f" % v))
    r = s.yearly_report(p)
    print("\na report's table (%d rows x %d columns):" % r.shape)
    print(r.head(3).to_string(index=False, float_format=lambda v: "%.1f" % v))
    t = s.tidy_report(r)
    print("\ntidy (%d rows):" % len(t))
    print(t.head(4).to_string(index=False))
    print("\nback in a report's shape:")
    print(s.report_again(t).head(3).to_string(float_format=lambda v: "%.1f" % v))

nb = s.nova_by_group(p)
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, ax = plt.subplots(figsize=(6.6, 4.6))
im = ax.imshow(nb.to_numpy(), cmap="viridis", vmin=0, vmax=1, aspect="auto")
ax.set_xticks(range(4), ["1\nunprocessed", "2\ningredients", "3\nprocessed", "4\nultra-processed"])
ax.set_yticks(range(len(nb)), nb.index)
for i in range(nb.shape[0]):
    for j in range(nb.shape[1]):
        v = nb.iat[i, j]
        ax.text(j, i, "%.0f%%" % (100 * v), ha="center", va="center", fontsize=8,
                color="black" if v > 0.6 else "white")
ax.set_xlabel("NOVA group")
ax.set_title("Share of each NOVA group within each food group")
ax.grid(False)
fig.colorbar(im, ax=ax, label="share of the group's products", shrink=0.8)
print("\nsaved", labplot.save(fig, "nova_heatmap"))
