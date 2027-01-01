"""The figures of the sample paper: figure_draft.pdf and figure_final.pdf."""
import sys
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from rmlab import RESULTS, names, stats

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42})


def draft():
    fig, ax = plt.subplots(figsize=(3.3, 2.3))
    ax.bar(["NB", "Words", "Ours"], [81.0277, 83.2675, 85.5072],
           color=["red", "lime", "blue"])
    ax.set_ylim(80, 86)                          # the axis does not start at zero
    ax.set_title("Results", fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / "figure_draft.pdf", metadata={"CreationDate": None})


def final():
    e5 = pd.read_csv(RESULTS / "e5_factorial.csv")
    e4 = pd.read_csv(RESULTS / "e4_runs.csv")
    c = pd.read_csv(RESULTS / "confirm.csv").set_index("hypothesis")
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.5), width_ratios=[1, 1.25])
    for m, name, style in (("char", "characters", "o-"), ("word12", "words", "s--")):
        g = e5[(e5.features == m) & (e5["size"] == 1600)].groupby("rate").accuracy
        a.errorbar(100 * g.mean().index, 100 * g.mean(), 100 * g.std(), fmt=style,
                   color="#1D4B47" if m == "char" else "#C46F28", capsize=2, ms=4)
        a.annotate(name, (20, 100 * g.mean().iloc[-1]), (-6, 8), ha="right",
                   textcoords="offset points")
    a.set(xlabel="damaged letters (%)", ylabel="accuracy (%)", ylim=(0, 100),
          xticks=[0, 5, 10, 20], title="(a) accuracy")
    n, rows = len(names.load()), []
    for rate, label in ((0.0, "clean names, 30 runs"), (0.1, "typing errors, 30 runs")):
        t = e4[e4.rate == rate].pivot(index="seed", columns="method", values="accuracy")
        d = t.char - t.word12
        rows.append((label, *stats.corrected_interval(d, 0.8 * n, 0.2 * n)))
    for h, label in (("H2", "clean names, locked"), ("H1", "typing errors, locked")):
        rows.append((label, *c.loc[h, ["difference", "low", "high"]]))
    for y, i in enumerate((0, 2, 1, 3)):
        label, m, lo, hi = rows[i]
        locked = "locked" in label
        b.plot([100 * lo, 100 * hi], [y, y], color="black", lw=1.2)
        b.plot(100 * m, y, "D" if locked else "o", color="black", ms=5,
               mfc="black" if locked else "white")
    b.axvline(0, color="grey", lw=0.8, ls=":")
    b.set(yticks=range(4), yticklabels=[rows[i][0] for i in (0, 2, 1, 3)],
          ylim=(3.5, -0.5), xlabel="characters minus words (points)",
          title="(b) differences, 95% intervals")
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(HERE / "figure_final.pdf", metadata={"CreationDate": None})


if __name__ == "__main__":
    draft()
    final()
