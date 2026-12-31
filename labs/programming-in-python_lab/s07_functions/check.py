"""The checks of Session 7. Run:  python3 check.py   or, for one step,  python3 check.py 7.4"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, source, step, true

F = "functions.py"


@step("7.1", F)
def fahrenheit():
    f = load("functions").fahrenheit
    for c, want in [(0, 32), (100, 212), (37, 98.6), (-40, -40)]:
        close(f(c), want, "fahrenheit(%s)" % c)


@step("7.2", F)
def is_leap():
    f = load("functions").is_leap
    for year, want in [(2024, True), (2026, False), (2000, True), (1900, False), (2100, False)]:
        equal(f(year), want, "is_leap(%d)" % year)


@step("7.3", F)
def digit_sum():
    f = load("functions").digit_sum
    for n, want in [(2026, 10), (0, 0), (7, 7), (1, 1), (1000001, 2), (987654321, 45)]:
        equal(f(n), want, "digit_sum(%d)" % n)


@step("7.4", F)
def is_prime():
    f = load("functions").is_prime
    small = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47}
    for n in range(-2, 50):
        equal(f(n), n in small, "is_prime(%d)" % n)
    equal(f(10**12 + 39), True, "is_prime(1000000000039)")
    equal(f(1000003 * 1000033), False, "is_prime(1000036000099)")


@step("7.5", F)
def count_primes():
    f = load("functions").count_primes
    for a, b, want in [(1, 100, 25), (2, 2, 1), (24, 28, 0), (1, 1000, 168), (90, 97, 1)]:
        equal(f(a, b), want, "count_primes(%d, %d)" % (a, b))
    true(source(F).count("is_prime(") >= 2, "count_primes should call is_prime")


@step("7.6", F)
def sigmoid():
    f = load("functions").sigmoid
    for z, want in [(0, 0.5), (2, 0.8807970779778823), (-2, 0.11920292202211755), (10, 0.9999546021312976)]:
        close(f(z), want, "sigmoid(%s)" % z)


@step("7.7", F)
def neuron():
    f = load("functions").neuron
    for args, want in [((1, 1, 20, 20, -30), 0.9999546021312976), ((1, 0, 20, 20, -30), 4.5397868702434395e-05),
                       ((0.5, 2, 1, -1, 1.5), 0.5)]:
        close(f(*args), want, "neuron%s" % (args,))


main()
