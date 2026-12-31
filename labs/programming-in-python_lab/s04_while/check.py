"""The checks of Session 4. Run:  python3 check.py   or, for one step,  python3 check.py 4.4"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import main, run, source, step, true


@step("4.1", "countdown.py")
def countdown():
    run("countdown.py", [3], shows=["3\n2\n1\nGo"])
    run("countdown.py", [1], shows=["1\nGo"])
    run("countdown.py", [0], shows=["Go"], hides=["1", "0"])


@step("4.2", "digits.py")
def digits():
    for n, total in [(2026, 10), (7, 7), (0, 0), (999999, 54), (1000001, 2)]:
        run("digits.py", [n], shows=[total])


@step("4.3", "guess.py")
def guess():
    out = run("guess.py", range(1, 101))
    low = out.lower().count("low")
    true("high" not in out.lower(), "with the guesses 1, 2, 3 ... no guess is too high before the right one")
    run("guess.py", range(1, 101), shows=["right"])
    true(str(low + 1) in out, "after %d guesses that were too low, the count should be %d\n    it printed: ... %s"
         % (low, low + 1, out.strip()[-60:]))
    out = run("guess.py", range(100, 0, -1))
    high = out.lower().count("high")
    true("low" not in out.lower() and str(high + 1) in out, "the guesses 100, 99, 98 ... should give only: too high")
    k = 0
    while low + high == 0 and k < 3:         # the secret number can be 1 or 100, but not in every game
        low = run("guess.py", range(1, 101)).lower().count("low")
        k += 1
    true(low + high > 0, "after a wrong guess the program should print Too low. or Too high. and ask again")


@step("4.4", "collatz.py")
def collatz():
    for n, steps, largest in [(6, 8, 16), (27, 111, 9232), (1, 0, 1), (97, 118, 9232)]:
        run("collatz.py", [n], shows=[steps, largest])


@step("4.5", "root.py")
def root():
    for a, root, steps in [(2, 1.41421356, 4), (144, 12.0, 8), ("0.25", 0.5, 5)]:
        run("root.py", [a], shows=[root, steps])
    true("sqrt" not in source("root.py"), "find the root with the loop, not with math.sqrt")


@step("4.6", "doubling.py")
def doubling():
    for rate, years in [(7, 11), (10, 8), (100, 1), (1, 70)]:
        run("doubling.py", [rate], shows=[years])


@step("4.7", "mean.py")
def mean():
    run("mean.py", ["31.5", 33, "35.5", ""], shows=[33.3333333])
    run("mean.py", [5, ""], shows=[5.0])
    run("mean.py", [""], hides=["Mean"], shows=["no"])


main()
