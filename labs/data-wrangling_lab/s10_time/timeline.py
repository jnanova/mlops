"""timeline.py (Session 10): dates and times. When were the products of Release 1 added, and changed?

    added_per_month(p)        products added in each calendar month, months without any included
    running_total(s)          the size of the database at the end of each month
    smooth(s, k)              the mean of the last k months
    group_shares_by_year(p)   the share of each food group among the products added each year
    in_india_time(p)          the times of adding, in Indian Standard Time
    weekday_hour(p)           products added on each day of the week, at each hour (IST)
    days_since_change(p, now) how long ago each product was last changed
"""
import pandas as pd

IST = "Asia/Kolkata"
# when the export was made (UTC): the "now" of the data set
SNAPSHOT = pd.Timestamp("2026-11-28 10:12:57")
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def added_per_month(p):
    """A Series indexed by the first day of each month (a DatetimeIndex, frequency "MS") from the month of the
    first product to the month of the last: the number of products added in that month (0 if none)."""
    # TODO 10.1: Resample to months
    raise NotImplementedError("TODO 10.1")


def running_total(s):
    """The running total of s: the number of products in the database at the end of each month."""
    # TODO 10.2: A running total
    raise NotImplementedError("TODO 10.2")


def smooth(s, k=3):
    """The mean of each month and the k - 1 months before it (missing for the first k - 1 months)."""
    # TODO 10.3: A rolling mean
    raise NotImplementedError("TODO 10.3")


def group_shares_by_year(p, first=2019):
    """A DataFrame: rows the years from first on (as integers), columns the food groups, each row the shares of
    the products added that year that have a food group (summing to 1)."""
    # TODO 10.4: The mix of foods added each year
    raise NotImplementedError("TODO 10.4")


def in_india_time(p):
    """The column created (UTC times without a time zone) as times in Indian Standard Time (time zone
    "Asia/Kolkata", 5 h 30 min ahead of UTC)."""
    # TODO 10.5: From UTC to Indian Standard Time
    raise NotImplementedError("TODO 10.5")


def weekday_hour(p):
    """A DataFrame: rows the days of the week in the order of DAYS, columns the hours 0 to 23 (IST), each entry
    the number of products added on that day at that hour (0 if none)."""
    # TODO 10.6: Which day, which hour?
    raise NotImplementedError("TODO 10.6")


def days_since_change(p, now):
    """For each product, the whole number of days from last_modified to now (a Timestamp)."""
    # TODO 10.7: How long ago?
    raise NotImplementedError("TODO 10.7")
