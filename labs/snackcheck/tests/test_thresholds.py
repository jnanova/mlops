"""Equivalence classes and boundary values of the levels (Lecture 29)."""

import pytest

from snackcheck.thresholds import DRINK, FOOD, Level, level

LOW, HIGH = FOOD["sugars"]  # 5.0 and 22.5 g per 100 g


@pytest.mark.parametrize(
    "value, expected",
    [
        (0.0, Level.LOW),  # smallest valid value
        (LOW, Level.LOW),  # on the lower boundary: still low
        (LOW + 0.01, Level.MEDIUM),  # just above it
        (12.0, Level.MEDIUM),  # a typical medium value
        (HIGH, Level.MEDIUM),  # on the upper boundary: not yet high
        (HIGH + 0.01, Level.HIGH),  # just above it
        (100.0, Level.HIGH),  # largest valid value
    ],
)
def test_sugars_in_food(value, expected):
    assert level(value, LOW, HIGH) is expected


@pytest.mark.parametrize("nutrient", sorted(DRINK))
def test_drink_limits_are_stricter_than_food_limits(nutrient):
    assert DRINK[nutrient][1] <= FOOD[nutrient][1]
