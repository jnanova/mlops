"""The checks of Session 20. Run:  python3 check.py   or, for one step,  python3 check.py 20.3"""
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, raises, run, step, true

F = "weather.py"
DATA = "../data/weather_2022.csv"
DAYS = [{"date": "2022-01-30", "tmin": 10.0, "tmax": None, "rain": 0.0}, {"date": "2022-01-31", "tmin": None, "tmax": 21.0, "rain": None},
        {"date": "2022-02-01", "tmin": 9.5, "tmax": 25.0, "rain": 0.0}, {"date": "2022-02-02", "tmin": 9.0, "tmax": 22.0, "rain": 1.2},
        {"date": "2022-02-03", "tmin": 9.0, "tmax": 25.0, "rain": 1.2}]


@step("20.1", F)
def to_number():
    f = load("weather").to_number
    for t, want in [("41.5", 41.5), ("", None), ("0.0", 0.0), ("-2", -2.0)]:
        equal(f(t), want, "to_number(%r)" % t)


@step("20.2", F)
def read_weather():
    f = load("weather").read_weather
    days = f(DATA, "Jodhpur")
    equal(len(days), 365, "the number of days of Jodhpur")
    equal(sorted(days[0]), ["date", "rain", "tmax", "tmin"], "the keys of a day, sorted")
    d = [d for d in days if d["date"] == "2022-05-14"][0]
    equal(d["tmax"], 46.3, "tmax of Jodhpur on 2022-05-14")
    true(any(d["tmax"] is None for d in f(DATA, "Chennai")), "days without a report should have tmax None")
    message = raises(ValueError, f, DATA, "Atlantis")
    true("Atlantis" in message, "the message of the ValueError should name the city; it is %r" % message)


@step("20.3", F)
def mean_known():
    f = load("weather").mean_known
    for v, want in [([1.0, None, 3.0], 2), ([None, 0.0], 0), ([5.5], 5.5)]:
        close(f(v), want, "mean_known(%s)" % v)
    equal(f([None, None]), None, "mean_known([None, None])")
    equal(f([]), None, "mean_known([])")


@step("20.4", F)
def hottest():
    m = load("weather")
    equal(m.hottest(DAYS)["date"], "2022-02-01", "the hottest of five days, the first with no tmax, two with 25.0")


@step("20.5", F)
def monthly_means():
    f = load("weather").monthly_means
    got = f(DAYS)
    equal(sorted(got), [1, 2], "the months of five days in January and February")
    close(got[1], 21, "the mean of January")
    close(got[2], 24, "the mean of February")
    equal(f([DAYS[0]]), {1: None}, "monthly_means of one day without a tmax")


@step("20.6", F)
def write_summary():
    f = load("weather").write_summary
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "s.csv")
        f(p, {1: 21.04, 2: None, 3: 30.0})
        with open(p, encoding="utf-8", newline="") as g:
            equal(g.read().replace("\r\n", "\n"), "month,mean_tmax\n1,21.0\n2,\n3,30.0\n", "the text of the file")


@step("20.7", "ask.py")
def ask_int():
    run("ask.py", ["7"], shows=["Month number 7"])
    out = run("ask.py", ["June", "6.5", "", "0", "13", "6"], shows=["Month number 6"])
    equal(out.count("Month (1 to 12)"), 6, "how often the question was asked for June, 6.5, an empty line, 0, 13 and 6")
    true(all(re.search(r"\w", part) for part in out.split("Month (1 to 12)")[2:]),
         "after every wrong input the program should say what is wrong, before it asks again")


main()
