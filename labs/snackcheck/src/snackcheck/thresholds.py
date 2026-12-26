"""Levels of a nutrient: low, medium or high, by the thresholds of the canteen policy.

The thresholds are those of the front-of-pack colour coding of the United Kingdom
(Department of Health and Food Standards Agency): a value is LOW at or below the first
number, HIGH above the second, and MEDIUM in between. Foods are judged per 100 g, drinks
per 100 ml.
"""

from __future__ import annotations

from enum import Enum

from snackcheck.model import Kind


class Level(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


# nutrient: (low if value <= this, high if value > this)
Thresholds = dict[str, tuple[float, float]]

FOOD: Thresholds = {
    "fat": (3.0, 17.5),
    "saturated_fat": (1.5, 5.0),
    "sugars": (5.0, 22.5),
    "salt": (0.3, 1.5),
}
DRINK: Thresholds = {
    "fat": (1.5, 8.75),
    "saturated_fat": (0.75, 2.5),
    "sugars": (2.5, 11.25),
    "salt": (0.3, 0.75),
}
BY_KIND: dict[Kind, Thresholds] = {Kind.FOOD: FOOD, Kind.DRINK: DRINK}


def level(value: float, low: float, high: float) -> Level:
    """LOW if value <= low, HIGH if value > high, MEDIUM otherwise."""
    if value > high:
        return Level.HIGH
    if value > low:
        return Level.MEDIUM
    return Level.LOW
