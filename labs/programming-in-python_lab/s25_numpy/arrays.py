"""NumPy arrays: one operation for all the numbers at once."""
import numpy as np


def to_celsius(f):
    """The temperatures of the array f, given in degrees Fahrenheit, in degrees Celsius."""
    # TODO 25.1: The same formula as for one number; no loop
    raise NotImplementedError("TODO 25.1")


def column_means(table):
    """The mean of each column of a table: one number for each column."""
    # TODO 25.2: The method mean with the right axis
    raise NotImplementedError("TODO 25.2")


def count_above(t, limit):
    """How many numbers of t are larger than limit, as an int. A missing number (nan) is not larger than anything."""
    # TODO 25.3: A comparison gives an array of True and False; sum counts the True ones
    raise NotImplementedError("TODO 25.3")


def fill_missing(t):
    """A new array like t, in which every missing number (nan) is replaced by the mean of the known ones."""
    # TODO 25.4: A copy, a mask of the missing places, and an assignment through the mask
    raise NotImplementedError("TODO 25.4")


def standardise(table):
    """Every column minus its mean, divided by its standard deviation."""
    # TODO 25.5: Two reductions along the rows, and broadcasting
    raise NotImplementedError("TODO 25.5")


def accuracy(predicted, true):
    """The share of the places in which the two arrays agree, as a float."""
    # TODO 25.6: The mean of an array of True and False
    raise NotImplementedError("TODO 25.6")


def softmax(z):
    """Turns scores into probabilities: e to the power of each score, divided by their sum. The largest score is
    subtracted first, so that no power is too large for the computer; the result is the same."""
    # TODO 25.7: Subtract the largest, then np.exp, then divide by the sum
    raise NotImplementedError("TODO 25.7")


def distances(table, point):
    """The distance of every row of the table from the point: one number for each row."""
    # TODO 25.8: Broadcasting, squares, a sum along each row, a square root
    raise NotImplementedError("TODO 25.8")
