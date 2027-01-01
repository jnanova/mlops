"""Comprehensions, sorting by a key, generators, and functions as values."""


def numbers(texts):
    """The numbers in a list of texts, as floats; empty texts are left out."""
    # TODO 17.1: One list comprehension with a condition
    raise NotImplementedError("TODO 17.1")


def transpose(m):
    """The transpose of a matrix (a list of rows): its columns become the rows."""
    # TODO 17.2: One new row for each column c: the elements row[c] of all rows
    raise NotImplementedError("TODO 17.2")


def matmul(a, b):
    """The product of the matrices a and b: element (r, c) is the dot product of row r of a and column c of b."""
    # TODO 17.3: Use the rows of transpose(b) as the columns of b, and sum(x * y for ...) for the dot product
    raise NotImplementedError("TODO 17.3")


def ranking(points):
    """The names of a dictionary name: points, the one with the most points first; equal points in alphabetical
    order."""
    # TODO 17.4: Use sorted with a key: a lambda that gives the tuple (-points, name)
    raise NotImplementedError("TODO 17.4")


def batches(items, size):
    """A generator: yields the list items in pieces of the given size; the last piece may be shorter."""
    # TODO 17.5: Yield the slices that start at 0, size, 2 * size, ...
    raise NotImplementedError("TODO 17.5")


def primes():
    """A generator that yields all prime numbers, 2, 3, 5, 7, ..., without an end."""
    # TODO 17.6: Keep the primes found so far; n is prime if none of them with p * p <= n divides it
    raise NotImplementedError("TODO 17.6")


def bisect(f, a, b, tol=1e-9):
    """A zero of the function f between a and b, where f(a) and f(b) have different signs, to within tol."""
    # TODO 17.7: Halve the interval; keep the half at whose ends f has different signs
    raise NotImplementedError("TODO 17.7")
