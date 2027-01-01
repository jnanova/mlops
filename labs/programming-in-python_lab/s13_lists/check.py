"""The checks of Session 13. Run:  python3 check.py   or, for one step,  python3 check.py 13.2"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, step, true

F = "lists.py"


@step("13.1", F)
def mean():
    f = load("lists").mean
    for v, want in [([3, 4, 8], 5), ([7], 7), ([-1.5, 1.5], 0), ([2, 2, 2, 3], 2.25)]:
        close(f(v), want, "mean(%s)" % v)


@step("13.2", F)
def largest_index():
    f = load("lists").largest_index
    for v, want in [([3, 9, 4], 1), ([5], 0), ([-8, -3, -5], 1), ([1, 2, 3], 2), ([4, 7, 7], 1), ([0, 0], 0)]:
        equal(f(v), want, "largest_index(%s)" % v)


@step("13.3", F)
def running_totals():
    f = load("lists").running_totals
    v = [5, 1, -2, 10]
    equal(f(v), [5, 6, 4, 14], "running_totals(%s)" % v)
    equal(v, [5, 1, -2, 10], "the list that was given, after the call")
    equal(f([]), [], "running_totals([])")


@step("13.4", F)
def scaled():
    f = load("lists").scaled
    v = [1, 2.5, -3]
    equal(f(v, 2), [2, 5.0, -6], "scaled(%s, 2)" % v)
    equal(v, [1, 2.5, -3], "the list that was given, after the call")


@step("13.5", F)
def scale():
    f = load("lists").scale
    v = [1, 2.5, -3]
    w = v
    got = f(v, 2)
    equal(w, [2, 5.0, -6], "the list [1, 2.5, -3] after scale(values, 2)")
    true(got is None, "scale changes the list and returns nothing")


@step("13.6", F)
def moving_average():
    f = load("lists").moving_average
    close(f([1, 2, 6, 3], 2), [1.5, 4, 4.5], "moving_average([1, 2, 6, 3], 2)")
    close(f([1, 2, 6, 3], 4), [3], "moving_average([1, 2, 6, 3], 4)")
    close(f([1, 2, 6], 1), [1, 2, 6], "moving_average([1, 2, 6], 1)")


@step("13.7", F)
def dot():
    f = load("lists").dot
    for w, x, want in [([1, 2, 3], [4, 5, 6], 32), ([0.5, -1], [2, 1], 0), ([2], [8], 16)]:
        close(f(w, x), want, "dot(%s, %s)" % (w, x))


main()
