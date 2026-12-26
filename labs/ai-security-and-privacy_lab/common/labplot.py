"""labplot.py: the look of the figures of the lab, and saving them.

    setup()            the lab's style for every figure that follows (fonts, grid, colours, sizes)
    save(fig, name)    saves fig as out/NAME.png (150 dots per inch) in the session folder, and returns the path
    PALETTE            the eight colours of the lab, distinguishable with the common kinds of colour blindness
    GROUP_COLOURS      one fixed colour for each food group, so that a group looks the same in every figure
    LINES              eight line styles to go with the eight colours, so that lines can be told apart in grey
"""
import os

import matplotlib

matplotlib.use("Agg")                  # figures are drawn into files: no window is needed
import matplotlib.pyplot as plt  # noqa: E402

# Okabe and Ito's palette (2008), safe for the common kinds of colour-vision deficiency; black before yellow, which
# is too pale in print and on a projector to come before the eighth line
PALETTE = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#000000", "#F0E442"]
LINES = ["-", "--", "-.", (0, (1, 1)), (0, (6, 2)), (0, (3, 1, 1, 1, 1, 1)), (0, (8, 2, 1, 2)), (0, (2, 3))]
GROUP_COLOURS = {
    "Sugary snacks": "#D55E00", "Cereals and potatoes": "#E69F00", "Beverages": "#56B4E9",
    "Milk and dairy products": "#0072B2", "Fats and sauces": "#CC79A7", "Salty snacks": "#009E73",
    "Fruits and vegetables": "#7FB800", "Composite foods": "#999999", "Fish, Meat, Eggs": "#8B4513",
    "Alcoholic beverages": "#6A3D9A", "Baby foods": "#F0E442",
}


def setup():
    plt.rcdefaults()
    plt.rcParams.update({
        "figure.figsize": (7.0, 4.2), "figure.dpi": 100, "savefig.dpi": 150, "savefig.bbox": "tight",
        "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.labelsize": 10,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.3,
        "grid.linewidth": 0.6, "axes.prop_cycle": matplotlib.cycler(color=PALETTE),
        "legend.frameon": False, "figure.constrained_layout.use": True,
    })


def save(fig, name, folder="out"):
    from matplotlib.ticker import MaxNLocator
    for ax in fig.axes:                       # epochs and steps are whole numbers: no ticks at 1.5
        if ax.get_xscale() == "linear" and ax.get_xlabel().split(" ")[0] in ("epoch", "step", "layer"):
            ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name + ".png")
    fig.savefig(path)
    plt.close(fig)
    return path
