"""The checks of Session 26. Run:  python3 check.py   or, for one step,  python3 check.py 26.3"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, source, step, true

try:
    import numpy as np
except ModuleNotFoundError:
    sys.exit("NumPy is not installed here. Activate your virtual environment, then: python3 -m pip install numpy")

F = "images.py"
DATA = "../data/digits.csv"
SMALL = np.arange(64).reshape(8, 8) % 17                      # not a digit, but no two rows or columns are equal


def images():
    """Ten images, one for each digit, and ten more with a little more ink: image d has the value d in row d."""
    a = np.zeros((20, 8, 8), dtype=int)
    for d in range(10):
        a[d, d % 8, :] = d + 1
        a[10 + d, d % 8, :] = d + 3
    return a, np.array(list(range(10)) * 2)


def same(got, want, what):
    true(got is not None, "%s is None: does the function end without return?" % what)
    true(isinstance(got, np.ndarray), "%s should be an array, but it is %s" % (what, type(got).__name__))
    equal(got.shape, want.shape, "the shape of " + what)
    true(bool(np.allclose(got, want)), "%s\n    expected:\n%s\n    got:\n%s" % (what, want, got))


@step("26.1", F)
def read_digits():
    a, d = load("images").read_digits(DATA)
    equal(a.shape, (1797, 8, 8), "the shape of the images")
    equal(d.shape, (1797,), "the shape of the digits")
    equal(d[:6].tolist(), [0, 1, 2, 3, 4, 5], "the first six digits")
    equal(a[0, 1].tolist(), [0, 0, 13, 15, 10, 15, 5, 0], "row 1 of image 0")
    true(a.dtype.kind == "i", "the images should hold whole numbers, but their type is %s" % a.dtype)


@step("26.2", F)
def negative():
    before = SMALL.copy()
    same(load("images").negative(SMALL), 16 - before, "the negative of a test image")
    true((SMALL == before).all(), "negative should leave the image that it is given as it was")


@step("26.3", F)
def mirror():
    m = load("images").mirror(SMALL)
    true(m is not None, "mirror returns None: does the function end without return?")
    if m.shape == SMALL.shape and (m == SMALL[::-1]).all():
        true(False, "mirror exchanges top and bottom; it should exchange left and right")
    same(m, np.fliplr(SMALL), "the mirror image of a test image")


@step("26.4", F)
def add_ink():
    f = load("images").add_ink
    for v in (4, -5, 0):
        w = np.minimum(np.maximum(SMALL + v, 0), 16)
        same(f(SMALL, v), w, "add_ink(test image, %d)" % v)


@step("26.5", F)
def mean_images():
    a, d = images()
    got = load("images").mean_images(a, d)
    want = np.zeros((10, 8, 8))
    for k in range(10):
        want[k, k % 8, :] = k + 2
    same(got, want, "mean_images of twenty small test images")


@step("26.6", F)
def nearest_mean():
    f = load("images").nearest_mean
    a, d = images()
    m = np.array([(a[k] + a[k + 10]) / 2 for k in range(10)])
    for k in (0, 3, 9):
        equal(f(a[k], m), k, "nearest_mean of a test image of the digit %d" % k)


@step("26.7", F)
def nearest_neighbours():
    f = load("images").nearest_neighbours
    known = np.zeros((6, 8, 8), dtype=int)
    known[:, 0, 0] = [1, 2, 3, 9, 10, 11]
    d = np.array([4, 7, 7, 2, 2, 2])
    x = np.zeros((8, 8), dtype=int)
    equal(f(x, known, d, 1), 4, "with k = 1: the digit of the nearest image")
    equal(f(x, known, d), 7, "with k = 3: two of the three nearest are images of a 7")
    equal(f(x, known, d, 6), 2, "with k = 6: three votes for 2, two for 7, one for 4")
    equal(f(x, known, d, 5), 2, "with k = 5: two votes for 2, two for 7, one for 4; the smallest of 2 and 7")
    known = np.full((3, 8, 8), 8)
    known[0, 0, 0] = 11                     # one value differs by 3: the sum of the squares is 9
    known[1, 5, 2:4] = 6                    # two values differ by 2: 8
    known[2, 7, 7] = 3                      # one value differs by 5: 25
    equal(f(np.full((8, 8), 8), known, np.array([5, 3, 6]), 1), 3,
          "with k = 1: the distance is the sum of the squares of the differences")


@step("26.8", F)
def confusion():
    f = load("images").confusion
    got = f(np.array([3, 3, 8, 8, 8]), np.array([3, 8, 8, 8, 3]))
    want = np.zeros((10, 10), dtype=int)
    want[3, 3], want[3, 8], want[8, 8], want[8, 3] = 1, 1, 2, 1
    if got is not None and got.shape == want.shape and (got == want.T).all() and not (want == want.T).all():
        true(False, "rows and columns are exchanged: the row is the true digit")
    f2 = f(np.array([1]), np.array([7]))
    true(f2 is not None and f2[1, 7] == 1 and f2.sum() == 1, "confusion([1], [7]) should have a 1 in row 1, column 7, and zeros elsewhere")
    same(got, want, "confusion([3, 3, 8, 8, 8], [3, 8, 8, 8, 3])")


main()
