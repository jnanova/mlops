"""Prints the calendar of any month from the year 1 on, in the calendar that is in use today (Gregorian)."""
import sys

NAMES = ("January February March April May June July August September October November December").split()


def is_leap(year):
    """True if year is a leap year."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(month, year):
    """The number of days of month (1 to 12) in year."""
    # TODO 8.3: February has 28 or 29 days; April, June, September and November have 30; the others 31
    raise NotImplementedError("TODO 8.3")


def days_before(day, month, year):
    """The number of days from 1 January of the year 1 to the given date, the date itself not counted."""
    # TODO 8.4: Days of the full years (with one more for every leap year), of the full months, and of this month
    raise NotImplementedError("TODO 8.4")


def weekday(day, month, year):
    """The day of the week: 0 for Monday, 1 for Tuesday, ... 6 for Sunday."""
    # TODO 8.5: 1 January of the year 1 is a Monday in this calendar: use the remainder by 7
    raise NotImplementedError("TODO 8.5")


def month_text(month, year):
    """The calendar of a month as a text of several lines, with the weeks starting on Monday."""
    # TODO 8.6: The name and year; the line Mo Tu We Th Fr Sa Su; then the days, 3 characters each, in weeks
    raise NotImplementedError("TODO 8.6")


# TODO 8.7: If this file is run as a program, print the month and year given on the command line
# (nothing yet: the program prints nothing)
