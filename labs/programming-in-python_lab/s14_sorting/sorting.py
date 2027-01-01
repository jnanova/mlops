"""Searching, sorting and shuffling a list."""
import random


def linear_search(values, x):
    """The index of the first x in the list values, or -1 if x is not in it."""
    # TODO 14.1: Look at the elements one after the other
    raise NotImplementedError("TODO 14.1")


def binary_search(values, x):
    """The index of x in the sorted list values, or -1 if x is not in it. Halves the range in every round."""
    # TODO 14.2: Keep a first and a last index; compare x with the element in the middle; leave one half out
    raise NotImplementedError("TODO 14.2")


def selection_sort(values):
    """Sorts the list values itself, the smallest first."""
    # TODO 14.3: For each place i, find the smallest element from i on and exchange it with the element at i
    raise NotImplementedError("TODO 14.3")


def shuffle(values):
    """Puts the list values itself into a random order; all orders are equally likely (Fisher and Yates)."""
    # TODO 14.4: From the last place down to 1: exchange the element with one at a random place from 0 to it
    raise NotImplementedError("TODO 14.4")
