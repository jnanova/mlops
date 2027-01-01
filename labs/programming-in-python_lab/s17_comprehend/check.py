"""The checks of Session 17. Run:  python3 check.py   or, for one step,  python3 check.py 17.3"""
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, step, true

F = "comprehend.py"


@step("17.1", F)
def numbers():
    f = load("comprehend").numbers
    equal(f(["3.5", "", "-2", "0"]), [3.5, -2.0, 0.0], 'numbers(["3.5", "", "-2", "0"])')
    equal(f([]), [], "numbers([])")


@step("17.2", F)
def transpose():
    f = load("comprehend").transpose
    for m, want in [([[1, 2, 3], [4, 5, 6]], [[1, 4], [2, 5], [3, 6]]), ([[7]], [[7]]), ([[1], [2]], [[1, 2]])]:
        equal(f(m), want, "transpose(%s)" % m)


@step("17.3", F)
def matmul():
    f = load("comprehend").matmul
    for a, b, want in [([[1, 2], [3, 4]], [[5, 6], [7, 8]], [[19, 22], [43, 50]]), ([[1, 2, 3]], [[1], [1], [1]], [[6]]),
                       ([[1], [2]], [[3, 4]], [[3, 4], [6, 8]])]:
        equal(f(a, b), want, "matmul(%s, %s)" % (a, b))


@step("17.4", F)
def ranking():
    f = load("comprehend").ranking
    p = {"Ravi": 41, "Asha": 47, "Kiran": 41, "Zoya": 50}
    equal(f(p), ["Zoya", "Asha", "Kiran", "Ravi"], "ranking(%s)" % p)


@step("17.5", F)
def batches():
    f = load("comprehend").batches
    equal(list(f([1, 2, 3, 4, 5, 6, 7], 3)), [[1, 2, 3], [4, 5, 6], [7]], "list(batches([1, ..., 7], 3))")
    equal(list(f([1, 2], 2)), [[1, 2]], "list(batches([1, 2], 2))")
    equal(list(f([], 2)), [], "list(batches([], 2))")
    true(iter(f([1], 1)) is not None and not isinstance(f([1], 1), list), "batches should yield its pieces, not return a list")


@step("17.6", F)
def primes():
    f = load("comprehend").primes
    equal(list(itertools.islice(f(), 12)), [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37], "the first 12 values of primes()")
    equal(next(itertools.islice(f(), 1999, None)), 17389, "the 2000th value of primes()")


@step("17.7", F)
def bisect():
    f = load("comprehend").bisect
    close(f(lambda x: x * x - 2, 0, 2), math.sqrt(2), "bisect(lambda x: x * x - 2, 0, 2)", tol=1e-8)
    close(f(math.cos, 1, 2), math.pi / 2, "bisect(math.cos, 1, 2)", tol=1e-8)
    close(f(lambda x: 5 - x, 0, 100), 5, "bisect(lambda x: 5 - x, 0, 100)", tol=1e-8)


main()
