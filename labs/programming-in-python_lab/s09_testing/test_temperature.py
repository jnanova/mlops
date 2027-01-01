"""Floats in tests: compare them with pytest.approx, not with ==."""
from pytest import approx

from temperature import celsius, fahrenheit


def test_body_temperature():
    assert fahrenheit(37) == approx(98.6)


def test_there_and_back():
    assert celsius(fahrenheit(21.7)) == approx(21.7)
