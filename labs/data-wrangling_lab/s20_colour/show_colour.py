"""show_colour.py (Session 20): palettes as different readers see them, and lines named where they end.
Saves out/palettes.png and out/direct_labels.png (and its PDF, for print)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s10_time")]
import matplotlib  # noqa: E402
import numpy as np  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
import colour as C  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import timeline  # noqa: E402

cm = matplotlib.colormaps
palettes = {"Okabe-Ito (the lab's)": labplot.PALETTE,
            "tab10 (matplotlib's default)": [matplotlib.colors.to_hex(c) for c in cm["tab10"].colors[:8]],
            "rainbow (jet)": [matplotlib.colors.to_hex(cm["jet"](x)) for x in np.linspace(0, 1, 8)],
            "viridis": [matplotlib.colors.to_hex(cm["viridis"](x)) for x in np.linspace(0, 1, 8)]}
t = C.palette_table(palettes)
print("the smallest Delta E between two colours of each palette:")
print(t.round(1).to_string())
fig, axs = plt.subplots(len(palettes), len(C.KINDS), figsize=(9, 3.6))
for i, (name, cols) in enumerate(palettes.items()):
    rgb = np.array([matplotlib.colors.to_rgb(c) for c in cols])
    for j, kind in enumerate(C.KINDS):
        ax = axs[i, j]
        ax.imshow(C.simulate(rgb, kind)[None, :, :], aspect="auto")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        if i == 0:
            ax.set_title(kind, fontsize=9)
        if j == 0:
            ax.set_ylabel(name.split(" (")[0], rotation=0, ha="right", va="center", fontsize=8)
        ax.set_xlabel("min dE %.0f" % t.iat[i, j], fontsize=7, labelpad=1)
fig.suptitle("Four palettes as five readers see them")
print("saved", labplot.save(fig, "palettes"))

p = labdata.load_release()
sh = timeline.group_shares_by_year(p)
fig, ax = plt.subplots(figsize=(7, 4))
for g in ["Sugary snacks", "Cereals and potatoes", "Beverages", "Milk and dairy products", "Salty snacks"]:
    ax.plot(sh.index, 100 * sh[g], marker="o", ms=3, color=labplot.GROUP_COLOURS[g], label=g)
ax.set_xlim(2019, 2027.6)
ax.set_xticks(range(2019, 2027))
ax.set_ylabel("share of the year's products (%)")
ax.set_title("Each year's new products: sugary snacks and cereals stay on top")
ax.legend()
C.direct_labels(ax)
print("saved", labplot.save(fig, "direct_labels"))
fig.savefig("out/direct_labels.pdf")
print("saved out/direct_labels.pdf (vector, for print)")
