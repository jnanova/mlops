"""make_figures.py (given): saves every chart of figures.FIGURES as figures/NAME.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
import labplot  # noqa: E402

labplot.setup()
import figures  # noqa: E402

for name, make in figures.FIGURES.items():
    labplot.save(make(), name, folder="figures")
    print("saved figures/%s.png" % name)
