"""figures.py: one function per chart of the report, each returning a matplotlib Figure. Name them in FIGURES;
make_figures.py saves them, and check_project.py checks them with chart_lint.

The example chart below is there to show the form; replace it with your own."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import labdata  # noqa: E402

p = labdata.load_release()


def finding1():
    s = p["food_group"].value_counts().sort_values()
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.barh(s.index, s.to_numpy(), color="#0072B2")
    ax.set_xlabel("products")
    ax.set_ylabel("food group")
    ax.set_title("Cereals and sugary snacks are the largest groups")
    return fig


def finding2():
    return finding1()


def finding3():
    return finding1()


FIGURES = {"finding1": finding1, "finding2": finding2, "finding3": finding3}
