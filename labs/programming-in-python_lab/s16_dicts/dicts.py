"""Dictionaries: counting, grouping, looking up."""


def count_words(words):
    """A dictionary that gives for every word of the list words how often it comes."""
    # TODO 16.1: Add 1 to the count of each word; a word that is new starts at 0
    raise NotImplementedError("TODO 16.1")


def top(counts, n):
    """The n most frequent words of the dictionary counts, as a list of tuples (word, count), the most frequent first.
    Words with equal counts are in alphabetical order."""
    # TODO 16.2: Make a list of the pairs (-count, word), sort it, and take the first n
    raise NotImplementedError("TODO 16.2")


def by_length(words):
    """A dictionary that gives for every word length the list of the different words of that length, in the order in
    which they first come."""
    # TODO 16.3: The value for each key is a list; append a word that is not in it yet
    raise NotImplementedError("TODO 16.3")


def invert(d):
    """The dictionary turned round: for every value of d, the sorted list of the keys that have this value."""
    # TODO 16.4: Go over d.items(); the old value is the new key
    raise NotImplementedError("TODO 16.4")


def bill(basket, prices):
    """The total price of a basket (item: quantity) with the prices (item: price of one), and the sorted list of the
    items that have no price: a tuple (total, missing)."""
    # TODO 16.5: Look up each item; if it has no price, put it on the list
    raise NotImplementedError("TODO 16.5")


def fib(n, known):
    """The Fibonacci number F(n). The dictionary known holds the numbers computed so far; it starts as {}."""
    # TODO 16.6: If n is in known, return its value; else compute it, keep it in known, and return it
    raise NotImplementedError("TODO 16.6")


def majority(labels):
    """The label that comes most often in the list labels; if several do, the one of them that comes first."""
    # TODO 16.7: Count the labels, then look for the largest count
    raise NotImplementedError("TODO 16.7")
