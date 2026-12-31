"""Tests of roman.py, written before the functions. Run them with:  python3 -m pytest test_roman.py"""
import pytest

from roman import digit, from_roman, to_roman


def test_digit_of_the_ones():
    assert digit(0, "I", "V", "X") == ""
    assert digit(3, "I", "V", "X") == "III"
    assert digit(4, "I", "V", "X") == "IV"
    assert digit(5, "I", "V", "X") == "V"
    assert digit(8, "I", "V", "X") == "VIII"
    assert digit(9, "I", "V", "X") == "IX"


def test_digit_of_the_tens():
    assert digit(4, "X", "L", "C") == "XL"
    assert digit(7, "X", "L", "C") == "LXX"


def test_to_roman():
    assert to_roman(1) == "I"
    assert to_roman(1994) == "MCMXCIV"
    assert to_roman(2026) == "MMXXVI"
    assert to_roman(3999) == "MMMCMXCIX"


def test_to_roman_outside():
    with pytest.raises(ValueError):
        to_roman(0)
    with pytest.raises(ValueError):
        to_roman(4000)


def test_from_roman():
    assert from_roman("III") == 3
    assert from_roman("MCMXCIV") == 1994
    assert from_roman("MMXXVI") == 2026
