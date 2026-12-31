"""The checks of Session 3. Run:  python3 check.py   or, for one step,  python3 check.py 3.3"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import main, run, step


@step("3.1", "even.py")
def even():
    for n, word, other in [(4, "even", "odd"), (7, "odd", "even"), (0, "even", "odd"), (-3, "odd", "even")]:
        run("even.py", [n], shows=[word], hides=[other])


@step("3.2", "grade.py")
def grade():
    for mark, letter in [(95, "A"), (90, "A"), ("89.5", "B"), (75, "B"), (74, "C"), (60, "C"), (59, "D"), (40, "D"),
                         ("39.5", "F"), (0, "F")]:
        others = ["Grade " + x for x in "ABCDF" if x != letter]
        run("grade.py", [mark], shows=["Grade " + letter], hides=others)


@step("3.3", "leap.py")
def leap():
    for year, leap_year in [(2024, True), (2026, False), (2000, True), (1900, False), (2100, False), (2400, True)]:
        words = ["leap year", "common year"]
        run("leap.py", [year], shows=[words[0] if leap_year else words[1]], hides=[words[1] if leap_year else words[0]])


@step("3.4", "triangle.py")
def triangle():
    for sides, name in [((3, 4, 5), "scalene"), ((5, 5, 5), "equilateral"), ((5, 5, 8), "isosceles"),
                        ((8, 5, 5), "isosceles"), ((5, 8, 5), "isosceles"), ((1, 2, 3), "not a triangle"),
                        ((3, 1, 2), "not a triangle"),
                        ((1, 3, 2), "not a triangle"), ((9, 2, 3), "not a triangle"), ((2, 9, 3), "not a triangle")]:
        others = [k for k in ("scalene", "equilateral", "isosceles", "not a triangle") if k != name]
        run("triangle.py", sides, shows=[name], hides=others)


@step("3.5", "electricity.py")
def electricity():
    for units, bill in [(0, "0.00"), (60, "180.00"), (100, "300.00"), (101, "305.00"), (300, "1300.00"),
                        (301, "1308.00"), (450, "2500.00")]:
        run("electricity.py", [units], shows=[bill])


@step("3.6", "iris.py")
def iris():
    for length, width, name in [("1.4", "0.2", "setosa"), ("4.7", "1.4", "versicolor"), ("6.0", "2.5", "virginica"),
                                ("5.0", "1.7", "versicolor"), ("1.9", "1.8", "setosa"), ("2.5", "1.0", "versicolor"),
                                ("5.0", "1.75", "virginica")]:
        others = [k for k in ("setosa", "versicolor", "virginica") if k != name]
        run("iris.py", [length, width], shows=[name], hides=others)


@step("3.7", "calculator.py")
def calculator():
    for a, sign, b, result in [(6, "+", 7, "13.0"), (6, "-", 7, "-1.0"), ("2.5", "*", 4, "10.0"), (9, "/", 4, "2.25"),
                               (9, "/", 0, "zero"), (0, "*", 0, "0.0"), (1, "%", 2, "%")]:
        run("calculator.py", [a, sign, b], shows=[result])


main()
