"""Practice tasks on Units 1 and 2: loops, strings, functions, recursion."""


def isbn_ok(isbn):
    """True if the 13 digits of the string isbn end with the right check digit: the digits, multiplied by
    1, 3, 1, 3, ... in turn from the left, must have a sum that is divisible by 10."""
    # TODO 12.1: Go over the 13 positions; even positions count once, odd positions three times
    raise NotImplementedError("TODO 12.1")


def time_text(seconds):
    """A number of seconds as hours:minutes:seconds, such as "2:05:09"; without the hours if there are none ("5:09")."""
    # TODO 12.2: Split with // and %; two digits for the seconds, and for the minutes when there are hours
    raise NotImplementedError("TODO 12.2")


def ways(n):
    """In how many ways can one climb a stair of n steps (n >= 0), taking one or two steps at a time?"""
    # TODO 12.4: The last stride was of one step or of two; add the ways for the two cases
    raise NotImplementedError("TODO 12.4")
