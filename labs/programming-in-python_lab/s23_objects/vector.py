"""Vectors of any length, with + - * and abs."""


class Vector:
    """A vector with the coordinates in a tuple: Vector([3, 4])."""

    def __init__(self, coords):
        self.coords = tuple(coords)

    def __repr__(self):
        return f"Vector({list(self.coords)})"

    def __eq__(self, other):
        return isinstance(other, Vector) and self.coords == other.coords

    def __add__(self, other):
        """self + other. ValueError if the lengths differ."""
        # TODO 23.1: Return a new Vector with the sums of the coordinates
        raise NotImplementedError("TODO 23.1")

    def __mul__(self, number):
        """self * number, a new Vector."""
        # TODO 23.2: Multiply every coordinate by the number
        raise NotImplementedError("TODO 23.2")

    def __sub__(self, other):
        """self - other, made of the two operations above."""
        return self + other * -1

    def __abs__(self):
        """The length of the vector: the square root of the sum of the squares of its coordinates."""
        # TODO 23.3: abs(v) calls this method
        raise NotImplementedError("TODO 23.3")
