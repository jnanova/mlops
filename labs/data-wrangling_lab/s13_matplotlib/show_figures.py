"""show_figures.py (Session 13): the figures of figures.py, saved in out/ (PNG, SVG, PDF)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
import figures as F  # noqa: E402

p = labdata.load_release()
fig = F.energy_hist(p)
ax = fig.axes[0]
F.mark_value(ax, p["energy_kcal"].median(), "median %.0f kcal" % p["energy_kcal"].median())
F.mark_value(ax, 900, "pure fat: 900")
print("the figure:", fig, "| its Axes:", fig.axes)
print("artists of the Axes: %d bars, %d lines, %d texts" % (len(ax.patches), len(ax.lines), len(ax.texts)))
for path in F.save_formats(fig, "out/energy_hist"):
    print("saved %-22s %8d bytes" % (path, os.path.getsize(path)))
fig = F.four_panels(p)
print("saved", F.save_formats(fig, "out/four_panels")[0])
ax = F.group_counts_bar(p)
ax.set_title("Products of each food group (Release 1)")
print("saved", F.save_formats(ax.figure, "out/group_counts")[0])
