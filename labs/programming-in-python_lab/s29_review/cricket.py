"""The practice tasks: the scores of a cricket team."""
import csv

import numpy as np


def overs_text(balls):
    """The number of overs as text: 6 balls make an over, and 75 balls are "12.3", 12 overs and 3 balls."""
    # TODO 29.1: This function has two errors: find them and mend them
    overs = balls / 6
    rest = balls % 10
    return f"{overs}.{rest}"


def read_scores(path):
    """A dictionary player: list of the player's innings, in the order of the file. An innings is a tuple (runs, balls,
    out) of two whole numbers and True or False."""
    # TODO 29.2: csv.DictReader, and a dictionary of lists
    raise NotImplementedError("TODO 29.2")


def average(innings):
    """The batting average: all the runs divided by the number of times the player was out; None if never out."""
    # TODO 29.3: Two sums and a test
    raise NotImplementedError("TODO 29.3")


class Scoreboard:
    """The score of an innings, ball by ball. A new scoreboard has 0 runs and 0 balls. add(runs) counts one ball and its
    runs; runs that are not 0 to 6 give a ValueError, and nothing changes. The object as text: 45 in 7.2 overs"""

    # TODO 29.4: The methods __init__, add and __repr__
    def __init__(self):
        raise NotImplementedError("TODO 29.4")


def strike_rates(runs, balls):
    """The runs for 100 balls, for two arrays of the same length. Where no ball was faced, the result is 0."""
    # TODO 29.5: An array of zeros, a mask, and one division
    raise NotImplementedError("TODO 29.5")
