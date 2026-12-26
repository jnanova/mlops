"""bench_isort.py: the doubling experiment for insertion sort in Python (Session 2)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import doubling  # noqa: E402
from isort import isort, make_input  # noqa: E402

# TODO 2.5: Run the doubling experiment with bench.doubling, sorting a fresh copy each time
