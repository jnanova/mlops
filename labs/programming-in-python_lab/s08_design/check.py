"""The checks of Session 8. Run:  python3 check.py   or, for one step,  python3 check.py 8.5"""
import calendar
import contextlib
import datetime
import io
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import equal, load, main, run, step


@step("8.1", "shapes.py")
def line():
    f = load("shapes").line
    equal(f(5), "*****", "line(5)")
    equal(f(3, "#"), "###", 'line(3, "#")')
    equal(f(char="-", width=4), "----", 'line(char="-", width=4)')


@step("8.2", "shapes.py")
def box():
    f = load("shapes").box
    for args, kw, want in [((5, 3), {}, "*****\n*   *\n*****\n"), ((4, 4, "#"), {"inside": "."}, "####\n#..#\n#..#\n####\n"),
                           ((3, 2), {}, "***\n***\n")]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            f(*args, **kw)
        equal(out.getvalue(), want, "the output of box%s" % (args,))


@step("8.3", "month.py")
def days_in_month():
    f = load("month").days_in_month
    for year in (2023, 2024, 1900, 2000):
        for month in range(1, 13):
            equal(f(month, year), calendar.monthrange(year, month)[1], "days_in_month(%d, %d)" % (month, year))


@step("8.4", "month.py")
def days_before():
    f = load("month").days_before
    for d, m, y in [(1, 1, 1), (31, 1, 1), (1, 2, 1), (1, 1, 2), (1, 3, 4), (1, 1, 5), (15, 8, 1947), (1, 3, 2000), (1, 1, 2001),
                    (1, 1, 2026), (31, 12, 2026)]:
        equal(f(d, m, y), datetime.date(y, m, d).toordinal() - 1, "days_before(%d, %d, %d)" % (d, m, y))


@step("8.5", "month.py")
def weekday():
    f = load("month").weekday
    for d, m, y in [(1, 1, 1), (15, 8, 1947), (26, 1, 1950), (29, 2, 2024), (30, 12, 2026), (1, 1, 2100)]:
        equal(f(d, m, y), datetime.date(y, m, d).weekday(), "weekday(%d, %d, %d)" % (d, m, y))


@step("8.6", "month.py")
def month_text():
    f = load("month").month_text
    equal(f(2, 2026).split("\n")[0].strip(), "February 2026", "the first line of month_text(2, 2026)")
    for month, year in [(2, 2026), (2, 2024), (8, 1947), (12, 2026), (5, 2022), (3, 2026)]:
        got = [line.split() for line in f(month, year).split("\n")[1:]]
        want = [line.split() for line in calendar.TextCalendar().formatmonth(year, month).rstrip("\n").split("\n")[1:]]
        equal(got, want, "the lines of month_text(%d, %d), as words" % (month, year))
        first = f(month, year).split("\n")[2]
        equal(first.index("1"), 3 * calendar.monthrange(year, month)[0] + 2,
              "the place of day 1 in its line, month_text(%d, %d)" % (month, year))


@step("8.7", "month.py")
def program():
    run("month.py", args=[12, 2026], shows=["December 2026", "Mo", "30", "31"])
    out = run("month.py", args=[8, 1947], shows=["August 1947"])
    equal(len(out.rstrip("\n").split("\n")), 7, "the number of lines printed for August 1947")


main()
