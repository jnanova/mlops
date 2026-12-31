"""The checks of Session 2. Run:  python3 check.py   or, for one step,  python3 check.py 2.3"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import main, run, source, step, true


@step("2.1", "bill.py")
def bill():
    run("bill.py", [1250, 4], shows=["312.50"])
    run("bill.py", ["99.9", 3], shows=["33.30"])
    run("bill.py", [100, 7], shows=["14.29"])


@step("2.2", "clock.py")
def clock():
    run("clock.py", [200], shows=["3 h 20 min"])
    run("clock.py", [59], shows=["0 h 59 min"])
    run("clock.py", [1440], shows=["24 h 0 min"])


@step("2.3", "notes.py")
def notes():
    for amount, n500, n200, n100 in [(1800, 3, 1, 1), (900, 1, 2, 0), (400, 0, 2, 0), (100, 0, 0, 1), (5000, 10, 0, 0)]:
        run("notes.py", [amount], shows=["500", n500, "200", n200, "100", n100])


@step("2.4", "distance.py")
def distance():
    run("distance.py", [0, 0, 3, 4], shows=["5.000"])
    run("distance.py", ["1.5", -2, "-1.5", 2], shows=["5.000"])
    run("distance.py", [1, 1, 2, 2], shows=["1.414"])


@step("2.5", "interest.py")
def interest():
    run("interest.py", [10000, 7, 10], shows=["19,671.51"])
    run("interest.py", [250000, "6.5", 3], shows=["301,987.41"])
    run("interest.py", [500, 5, 0], shows=["500.00"])


@step("2.6", "accuracy.py")
def accuracy():
    run("accuracy.py", [28, 30], shows=["93.3%"])
    run("accuracy.py", [1, 8], shows=["12.5%"])
    run("accuracy.py", [297, 297], shows=["100.0%"])


@step("2.7", "tenths.py")
def tenths():
    run("tenths.py", ["0.1", "0.2", "0.3"], shows=["False", "True"])
    run("tenths.py", ["0.5", "0.25", "0.75"], shows=["True", "True"])
    run("tenths.py", ["1", "2", "4"], shows=["False", "False"])
    true("isclose" in source("tenths.py"), "use math.isclose for the second line")


main()
