"""The leap year function of Session 7. It is right: do not change it. Your tests go into test_leap.py."""


def is_leap(year):
    """True if year is a leap year."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
