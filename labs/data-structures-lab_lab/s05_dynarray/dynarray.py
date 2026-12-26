"""dynarray.py: a growable array in Python (Session 5), written as dynarray.c is: a fixed-size list plays the part of
the block of memory, and the functions below are the only ones that touch it. Python's own list grows in the same
way inside the interpreter; bench_dynarray.py compares the two."""


class DynArray:
    """The fields of a dynamic array, as in dynarray.h: a record, used by the functions below."""

    def __init__(self, growth="double", add=0):
        self.store = []            # a list of length cap, used as a block of memory: never appended to
        self.n = 0                 # the elements store[0 .. n-1] are in use
        self.cap = 0
        self.growth = growth       # "double" or "add"
        self.add = add
        self.grows = 0             # changes of capacity
        self.copies = 0            # elements copied by those changes


def da_get(d, i):
    """Element i; IndexError if i is out of range (a negative i is out of range too)."""
    if not 0 <= i < d.n:
        raise IndexError(i)
    return d.store[i]


def da_set(d, i, x):
    if not 0 <= i < d.n:
        raise IndexError(i)
    d.store[i] = x


def resize(d, newcap):
    """Moves the elements into a new store of newcap places, counting the change and the copies."""
    # TODO 5.6: Make a new store of newcap places, copy the n elements one by one, and count
    raise NotImplementedError("TODO 5.6")


def da_push(d, x):
    # TODO 5.7: Grow by the chosen rule when the store is full; then store x
    raise NotImplementedError("TODO 5.7")


def da_pop(d):
    """Removes and returns the last element; IndexError if the array is empty."""
    # TODO 5.8: Take the last element; halve the store when only a quarter of it is in use
    raise NotImplementedError("TODO 5.8")
