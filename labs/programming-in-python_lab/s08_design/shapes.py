"""Boxes of characters: default values and keyword arguments."""


# TODO 8.1: Define line(width, char="*") : return a string of width times char
def line(width, char="*"):
    """A line of width equal characters."""
    raise NotImplementedError("TODO 8.1")


def box(width, height, char="*", inside=" "):
    """Prints a box, width characters wide and height lines high (both at least 2)."""
    # TODO 8.2: Print the box with line: a full line, height - 2 lines with one char at each end, a full line
    raise NotImplementedError("TODO 8.2")


if __name__ == "__main__":
    box(12, 4)
    print()
    box(12, 4, inside=".")
    print()
    box(width=8, height=3, char="#")
