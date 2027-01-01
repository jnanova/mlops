"""Tuples, zip and enumerate, and sets."""
import random


def min_max(values):
    """The smallest and the largest value of a list that is not empty, as a tuple."""
    # TODO 15.1: One loop, two names; return both with a comma between them
    raise NotImplementedError("TODO 15.1")


def distance(p, q):
    """The distance of two points with the same number of coordinates (tuples or lists)."""
    # TODO 15.2: Go over the pairs of coordinates with zip and add the squares of their differences
    raise NotImplementedError("TODO 15.2")


def nearest(point, points):
    """The index of the point in the list points that is nearest to point; the first one if several are."""
    # TODO 15.3: Go over the points with enumerate and remember the index of the nearest so far
    raise NotImplementedError("TODO 15.3")


def common_words(text1, text2):
    """The words that are in both texts, each once, in alphabetical order, as a list. Words are separated by spaces."""
    # TODO 15.4: Make a set of the words of each text; take what is in both; sort it
    raise NotImplementedError("TODO 15.4")


def jaccard(a, b):
    """The Jaccard similarity of two sets that are not both empty: the size of what they share, divided by the
    size of what they have together."""
    # TODO 15.5: Use & and |
    raise NotImplementedError("TODO 15.5")


def first_repeated(items):
    """The first item of the list that has already come before it, or None if no item comes twice."""
    # TODO 15.6: Keep a set of the items seen so far
    raise NotImplementedError("TODO 15.6")


def split_data(items, test_share, seed):
    """The items in two lists (train, test): a random share test_share of them, rounded to a whole number, is the test
    set. The same seed gives the same split; the list items is not changed."""
    # TODO 15.7: Shuffle a copy with random.Random(seed).shuffle and cut it with two slices
    raise NotImplementedError("TODO 15.7")
