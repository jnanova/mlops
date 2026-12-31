"""The weather of six cities of India in 2022, from the file weather_2022.csv."""
import csv


def to_number(text):
    """The number in a text as a float, or None if the text is empty (no report for that day)."""
    # TODO 20.1: An empty text becomes None and not 0
    raise NotImplementedError("TODO 20.1")


def read_weather(path, city):
    """The days of one city as a list of dictionaries with the keys date (a string), tmin, tmax and rain (a float or
    None). Raises a ValueError if the file has no line for the city."""
    # TODO 20.2: Go through csv.DictReader(f), keep the rows of the city, convert with to_number
    raise NotImplementedError("TODO 20.2")


def mean_known(values):
    """The mean of the numbers in a list, without the values None; None if there is no number."""
    # TODO 20.3: Make a list of the known values first
    raise NotImplementedError("TODO 20.3")


def hottest(days):
    """The day (a dictionary) with the highest tmax; days without a tmax are left out. The first one if several."""
    # TODO 20.4: max with a key, over the days whose tmax is not None
    raise NotImplementedError("TODO 20.4")


def monthly_means(days):
    """A dictionary month (1 to 12): mean of the known tmax of that month."""
    # TODO 20.5: Group the values by month; the month is int(date[5:7]); then use mean_known
    raise NotImplementedError("TODO 20.5")


def write_summary(path, means):
    """Writes the monthly means to a CSV file with the header month,mean_tmax, the numbers with 1 decimal; the field is
    empty where the mean is None."""
    # TODO 20.6: csv.writer(f) has a method writerow, which takes a list
    raise NotImplementedError("TODO 20.6")
