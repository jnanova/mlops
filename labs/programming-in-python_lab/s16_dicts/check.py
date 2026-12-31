"""The checks of Session 16. Run:  python3 check.py   or, for one step,  python3 check.py 16.2"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import equal, load, main, step

F = "dicts.py"


@step("16.1", F)
def count_words():
    f = load("dicts").count_words
    equal(f("to be or not to be".split()), {"to": 2, "be": 2, "or": 1, "not": 1}, 'count_words("to be or not to be".split())')
    equal(f([]), {}, "count_words([])")


@step("16.2", F)
def top():
    f = load("dicts").top
    c = {"to": 2, "be": 2, "or": 1, "not": 1, "question": 3}
    equal(f(c, 3), [("question", 3), ("be", 2), ("to", 2)], "top(%s, 3)" % c)
    equal(f(c, 9), [("question", 3), ("be", 2), ("to", 2), ("not", 1), ("or", 1)], "top(%s, 9)" % c)


@step("16.3", F)
def by_length():
    f = load("dicts").by_length
    w = "the sky and the sea are one".split()
    equal(f(w), {3: ["the", "sky", "and", "sea", "are", "one"]}, "by_length(%s)" % w)
    w = "a bird on a branch sang".split()
    equal(f(w), {1: ["a"], 4: ["bird", "sang"], 2: ["on"], 6: ["branch"]}, "by_length(%s)" % w)


@step("16.4", F)
def invert():
    f = load("dicts").invert
    d = {"Meena": "blue", "Arun": "red", "Divya": "blue"}
    equal(f(d), {"blue": ["Divya", "Meena"], "red": ["Arun"]}, "invert(%s)" % d)
    equal(d, {"Meena": "blue", "Arun": "red", "Divya": "blue"}, "the dictionary d after the call")


@step("16.5", F)
def bill():
    f = load("dicts").bill
    prices = {"rice": 60, "dal": 140, "milk": 32.5}
    equal(f({"rice": 5, "milk": 2}, prices), (365, []), 'bill({"rice": 5, "milk": 2}, prices)')
    equal(f({"tea": 1, "dal": 1, "salt": 2}, prices), (140, ["salt", "tea"]), 'bill({"tea": 1, "dal": 1, "salt": 2}, prices)')
    equal(f({}, prices), (0, []), "bill({}, prices)")


@step("16.6", F)
def fib():
    f = load("dicts").fib
    for n, want in [(0, 0), (1, 1), (10, 55), (90, 2880067194370816120)]:
        equal(f(n, {}), want, "fib(%d, {})" % n)
    known = {}
    f(12, known)
    equal(known.get(11), 89, "known[11] after fib(12, known)")


@step("16.7", F)
def majority():
    f = load("dicts").majority
    for v, want in [(["cat", "dog", "cat"], "cat"), (["b", "a", "a", "b"], "b"), ([3], 3), ([1, 2, 2, 3, 3, 3], 3)]:
        equal(f(v), want, "majority(%s)" % v)


main()
