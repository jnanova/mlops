"""The iris flowers as objects."""
import csv
from dataclasses import dataclass


# TODO 23.4: Write the data class Flower with four floats and the string species, and the method point
class Flower:
    """The four measurements of a flower in cm, and its species."""

    def __init__(self, *values):
        raise NotImplementedError("TODO 23.4")


def read_flowers(path):
    """The list of the flowers in a CSV file whose columns stand in the order of the fields of Flower."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))[1:]
    return [Flower(float(a), float(b), float(c), float(d), species) for a, b, c, d, species in rows]
