"""The checks of Session 25. Run:  python3 check.py   or, for one step,  python3 check.py 25.3"""
import ast
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, source, step, true

try:
    import numpy as np
except ModuleNotFoundError:
    sys.exit("NumPy is not installed here. Activate your virtual environment, then: python3 -m pip install numpy")

F = "arrays.py"
NAN = float("nan")
T = np.array([[1.0, 10.0], [3.0, 10.5], [5.0, 12.5]])


def array(got, want, what):
    """An array of the right shape with the right numbers."""
    true(got is not None, "%s is None: does the function end without return?" % what)
    true(isinstance(got, np.ndarray), "%s should be an array, but it is %s" % (what, type(got).__name__))
    want = np.array(want, dtype=float)
    equal(got.shape, want.shape, "the shape of " + what)
    true(not np.isnan(got.astype(float)).any(), "%s has a nan: %s" % (what, got))
    close(got.tolist(), want.tolist(), what)


def no_loop(name):
    """The function should not go through the numbers one by one."""
    for part in ast.walk(ast.parse(source(F))):
        if isinstance(part, ast.FunctionDef) and part.name == name:
            loops = [p for p in ast.walk(part) if isinstance(p, (ast.For, ast.While, ast.comprehension))]
            true(loops == [], "%s gives the right result; now write it for the whole array, without a loop" % name)


@step("25.1", F)
def to_celsius():
    array(load("arrays").to_celsius(np.array([32.0, 212.0, 98.6, 50.9, -40.0])), [0, 100, 37, 10.5, -40],
          "to_celsius([32, 212, 98.6, 50.9, -40])")
    no_loop("to_celsius")


@step("25.2", F)
def column_means():
    array(load("arrays").column_means(T), [3, 11], "column_means of a table with 3 rows and 2 columns")
    no_loop("column_means")


@step("25.3", F)
def count_above():
    f = load("arrays").count_above
    equal(f(np.array([39.5, 40.0, 40.1, NAN, 44.0]), 40), 2, "count_above([39.5, 40, 40.1, nan, 44], 40)")
    equal(f(np.array([1.0, 2.0]), 5), 0, "count_above([1, 2], 5)")
    equal(type(f(np.array([1.0]), 0)).__name__, "int", "the type of the result")
    no_loop("count_above")


@step("25.4", F)
def fill_missing():
    f = load("arrays").fill_missing
    t = np.array([2.0, NAN, 4.0, NAN, 9.0])
    array(f(t), [2, 5, 4, 5, 9], "fill_missing([2, nan, 4, nan, 9])")
    true(np.isnan(t).sum() == 2, "fill_missing should leave the array that it is given as it was")
    array(f(np.array([1.0, 2.0])), [1, 2], "fill_missing([1, 2])")


@step("25.5", F)
def standardise():
    f = load("arrays").standardise
    z = f(T)
    s, q = (8 / 3) ** 0.5, (7 / 6) ** 0.5
    array(z, [[-2 / s, -1 / q], [0, -0.5 / q], [2 / s, 1.5 / q]], "standardise of a table with 3 rows and 2 columns")
    no_loop("standardise")


@step("25.6", F)
def accuracy():
    f = load("arrays").accuracy
    close(f(np.array([1, 0, 2, 2]), np.array([1, 1, 2, 2])), 0.75, "accuracy([1, 0, 2, 2], [1, 1, 2, 2])")
    close(f(np.array(["a", "b"]), np.array(["b", "a"])), 0, 'accuracy(["a", "b"], ["b", "a"])')


@step("25.7", F)
def softmax():
    f = load("arrays").softmax
    array(f(np.array([1.0, 1.0, 1.0, 1.0])), [0.25] * 4, "softmax([1, 1, 1, 1])")
    array(f(np.array([0.0, np.log(3)])), [0.25, 0.75], "softmax([0, log 3])")
    array(f(np.array([1000.0, 1000.0])), [0.5, 0.5], "softmax([1000, 1000])")


@step("25.8", F)
def distances():
    f = load("arrays").distances
    array(f(np.array([[0.0, 0.0], [3.0, 4.0], [1.0, 1.0]]), np.array([0.0, 0.0])), [0, 5, 2 ** 0.5], "distances of three points from (0, 0)")
    array(f(np.array([[1.0, 2.0, 3.0, 4.0]]), np.array([0.0, 2.0, 1.0, 2.0])), [3], "distances of one point in four dimensions")
    no_loop("distances")


main()
