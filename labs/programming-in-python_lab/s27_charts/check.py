"""The checks of Session 27. Run:  python3 check.py   or, for one step,  python3 check.py 27.3
The checks look at the parts of the figure (its lines, bars, names), not at the picture."""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, step, true

os.environ["MPLBACKEND"] = "Agg"                                # no window is needed
try:
    import matplotlib.pyplot as plt
    import numpy as np
except ModuleNotFoundError as e:
    sys.exit("%s is not installed here. Activate your virtual environment, then: python3 -m pip install numpy matplotlib" % e.name)

F = "charts.py"


def axes(fig, what):
    true(fig is not None and hasattr(fig, "axes"), "%s should return the figure" % what)
    equal(len(fig.axes), 1, "the number of pairs of axes")
    ax = fig.axes[0]
    plt.close(fig)
    true(ax.has_data(), "nothing is drawn yet (TODO in %s)" % F)
    return ax


def names(ax, x=None, y=None):
    if x:
        true(ax.get_xlabel().strip() != "", "the x axis has no name (ax.set_xlabel)")
    if y:
        true(ax.get_ylabel().strip() != "", "the y axis has no name (ax.set_ylabel)")


def legend(ax, want):
    g = ax.get_legend()
    true(g is not None, "there is no legend (ax.legend(), after the labels)")
    got = [t.get_text() for t in g.get_texts()]
    for w in want:
        true(w in got, "the legend should name %r; it has %s" % (w, got))


@step("27.1", F)
def temperature_chart():
    ax = axes(load("charts").temperature_chart(["Jan", "Feb", "Mar"], {"A": [1, 2, 3], "B": [9, 8, 9]}), "temperature_chart")
    equal(len(ax.lines), 2, "the number of lines for two cities")
    close([list(l.get_ydata()) for l in ax.lines], [[1, 2, 3], [9, 8, 9]], "the values of the lines")
    names(ax, 1, 1)
    true("°C" in ax.get_ylabel(), "the name of the y axis should tell the unit, °C; it is %r" % ax.get_ylabel())
    legend(ax, ["A", "B"])


@step("27.2", F)
def word_chart():
    ax = axes(load("charts").word_chart(["star", "rain", "moon"], [9, 5, 2]), "word_chart")
    equal(len(ax.patches), 3, "the number of bars")
    true(all(abs(b.get_height() - 0.8) < 0.5 for b in ax.patches) and [b.get_width() for b in ax.patches] == [9, 5, 2],
         "the bars should be horizontal (ax.barh) and as long as the counts")
    equal([t.get_text() for t in ax.get_yticklabels()], ["star", "rain", "moon"], "the names of the bars")
    lo, hi = ax.get_ylim()
    true(lo > hi, "the first word should be at the top (ax.invert_yaxis())")
    true(ax.get_xlim()[0] == 0, "the bars should begin at 0")
    names(ax, 1)


@step("27.3", F)
def dice_sums():
    s = load("charts").dice_sums(20000, np.random.default_rng(5))
    true(isinstance(s, np.ndarray) and s.shape == (20000,), "dice_sums(20000, rng) should be an array of 20000 numbers")
    equal((int(s.min()), int(s.max())), (2, 12), "the smallest and the largest sum")
    true(abs((s == 7).mean() - 1 / 6) < 0.012 and abs((s == 2).mean() - 1 / 36) < 0.006,
         "7 should come in about 1 of 6 throws and 2 in about 1 of 36; here they come in %.3f and %.3f" % ((s == 7).mean(), (s == 2).mean()))


@step("27.4", F)
def dice_chart():
    sums = np.array([2, 7, 7, 7, 8, 8, 12, 3, 6, 7])
    ax = axes(load("charts").dice_chart(sums), "dice_chart")
    equal(len(ax.patches), 11, "the number of bars, one for each sum from 2 to 12")
    close([b.get_height() for b in ax.patches], [0.1, 0.1, 0, 0, 0.1, 0.4, 0.2, 0, 0, 0, 0.1], "the heights of the bars, as shares")
    close([b.get_x() + b.get_width() / 2 for b in ax.patches], list(range(2, 13)), "the middles of the bars")
    equal(len(ax.lines), 1, "the number of plots with the exact probabilities")
    close(list(ax.lines[0].get_ydata()), [(6 - abs(s - 7)) / 36 for s in range(2, 13)], "the exact probabilities")
    names(ax, 1, 1)
    true(ax.get_legend() is not None, "there is no legend (ax.legend(), after the labels)")


@step("27.5", F)
def flower_chart():
    a = np.array([1.0, 1.5, 4.0, 5.0, 6.0])
    b = np.array([0.1, 0.2, 1.0, 1.5, 2.0])
    c = np.array(["setosa", "setosa", "virginica", "versicolor", "virginica"])
    ax = axes(load("charts").flower_chart(a, b, c), "flower_chart")
    equal(len(ax.collections), 3, "the number of scatter plots, one for each species")
    legend(ax, ["setosa", "versicolor", "virginica"])
    for p in ax.collections:
        k = c == p.get_label()
        close(sorted(map(list, p.get_offsets().tolist())), sorted(map(list, zip(a[k], b[k]))), "the points of " + p.get_label())
    forms = {str(p.get_paths()[0].vertices.shape) + str(p.get_paths()[0].vertices[:3].round(2).tolist()) for p in ax.collections}
    equal(len(forms), 3, "the number of different markers (a reader may not see the colours)")
    names(ax, 1, 1)


@step("27.6", F)
def random_walk():
    f = load("charts").random_walk
    p = f(1000, np.random.default_rng(3))
    equal(len(p), 1001, "the number of places of a walk with 1000 steps")
    equal(int(p[0]), 0, "the first place")
    equal(sorted(set(np.abs(np.diff(p)).tolist())), [1], "the lengths of the steps")
    up = (np.diff(p) == 1).mean()
    true(0.4 < up < 0.6, "about half of the steps should go up; here it is a share of %.2f" % up)
    equal(f(0, np.random.default_rng(3)).tolist(), [0], "a walk with no steps")


@step("27.7", F)
def typical_distance():
    d = load("charts").typical_distance(100, 3000, np.random.default_rng(8))
    true(9.3 < d < 10.7, "typical_distance(100, 3000, rng) should be near 10, but it is %.2f" % d)
    close(load("charts").typical_distance(1, 50, np.random.default_rng(8)), 1, "typical_distance(1, 50, rng)")


main()
