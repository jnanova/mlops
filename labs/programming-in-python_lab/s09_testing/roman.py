"""Roman numerals from 1 to 3999, in both directions."""


def digit(d, one, five, ten):
    """The Roman form of one decimal digit d (0 to 9), with the signs for one, five and ten of its place."""
    # TODO 9.3: 9 is one ten, 4 is one five; the others are a five from 5 on, followed by the right number of ones
    raise NotImplementedError("TODO 9.3")


def to_roman(n):
    """The Roman numeral of a whole number from 1 to 3999."""
    if not 1 <= n <= 3999:
        raise ValueError(f"no Roman numeral for {n}")
    # TODO 9.4: Join the thousands (M repeated), the hundreds (C, D, M), the tens (X, L, C) and the ones (I, V, X)
    raise NotImplementedError("TODO 9.4")


def value(sign):
    """The value of one Roman sign."""
    if sign == "I":
        return 1
    if sign == "V":
        return 5
    if sign == "X":
        return 10
    if sign == "L":
        return 50
    if sign == "C":
        return 100
    if sign == "D":
        return 500
    return 1000


def from_roman(text):
    """The number that a Roman numeral stands for."""
    # TODO 9.5: Add the value of each sign, but subtract it if the sign after it has a larger value
    raise NotImplementedError("TODO 9.5")
