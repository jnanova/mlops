"""rmlab: the small programs of the course Research Methods in AI.

names       the data and the methods of the names study
stats       intervals, tests, corrections, power
net         a small neural network, for the lesson on random seeds
agree       agreement between raters
litsearch   duplicates, screening and snowballing for a literature search
refs        checks the references of a paper against saved records
forking     simulations of flexible analysis when nothing is going on
manifest    records what an experiment ran on
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
__version__ = "1.0"
