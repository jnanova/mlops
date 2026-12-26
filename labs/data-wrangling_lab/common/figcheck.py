"""figcheck.py: what the tests of Units 3 to 5 read from a matplotlib figure, so that a figure can be checked
without looking at it.

    axes(fig)            the Axes of the figure that hold a plot (colour bars left out)
    labels(ax)           (x label, y label, title) of an Axes
    bar_heights(ax)      the heights of the bars (the widths, for horizontal bars) of an Axes, in drawing order
    bar_labels(ax)       the tick labels of the category axis of a bar chart
    line_data(ax)        [(x, y)] of each line of an Axes, as numpy arrays
    point_count(ax)      the number of points drawn by the scatter plots of an Axes
    texts(ax)            the strings of the text annotations of an Axes
"""
import numpy as np
from matplotlib.collections import PathCollection
from matplotlib.patches import Rectangle


def axes(fig):
    return [a for a in fig.axes if a.get_label() != "<colorbar>"]


def labels(ax):
    return ax.get_xlabel(), ax.get_ylabel(), ax.get_title()


def _bars(ax):
    return [p for p in ax.patches if isinstance(p, Rectangle)]


def bar_heights(ax):
    bars = _bars(ax)
    horizontal = bars and len({round(b.get_x(), 9) for b in bars}) == 1 and \
        len({round(b.get_height(), 9) for b in bars}) == 1 and len(bars) > 1
    return [b.get_width() if horizontal else b.get_height() for b in bars]


def bar_labels(ax):
    bars = _bars(ax)
    horizontal = bars and len({round(b.get_x(), 9) for b in bars}) == 1 and len(bars) > 1
    ticks = ax.get_yticklabels() if horizontal else ax.get_xticklabels()
    return [t.get_text() for t in ticks]


def line_data(ax):
    return [(np.asarray(ln.get_xdata(), dtype=float), np.asarray(ln.get_ydata(), dtype=float)) for ln in ax.lines]


def point_count(ax):
    return sum(len(c.get_offsets()) for c in ax.collections if isinstance(c, PathCollection))


def texts(ax):
    return [t.get_text() for t in ax.texts]
