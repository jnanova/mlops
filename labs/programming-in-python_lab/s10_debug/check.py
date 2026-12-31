"""The checks of Session 10. Run:  python3 check.py   or, for one step,  python3 check.py 10.3"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, judge, load, main, run, source, step, true


@step("10.1", "shares.py")
def shares():
    run("shares.py", [1250, 4], shows=["312.50"])


@step("10.2", "average.py")
def average():
    run("average.py", ["31.5", 33, "35.5", ""], shows=["3", "33.33"])
    run("average.py", [""], shows=["no numbers"])


@step("10.3", "digits.py")
def digits():
    f = load("digits").digit_sum
    for n, want in [(2026, 10), (0, 0), (999, 27), (1000001, 2)]:
        equal(f(n), want, "digit_sum(%d)" % n)
    run("digits.py", lines=["10"])


@step("10.4", "coldest.py")
def coldest():
    run("coldest.py", [31, "28.5", 30, ""], shows=[28.5])
    run("coldest.py", [-2, 5, -7, 0, ""], shows=[-7.0])
    run("coldest.py", [12, ""], shows=[12.0])


@step("10.5", "primes.py")
def primes():
    f = load("primes").is_prime
    small = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47}
    for n in range(2, 50):
        equal(f(n), n in small, "is_prime(%d)" % n)


@step("10.6", "interest.py")
def interest():
    f = load("interest").value_after
    for args, want in [((1000, 10, 3), 1331), ((1000, 10, 0), 1000), ((1000, 10, 1), 1100), ((500, 4, 2), 540.8)]:
        close(f(*args), want, "value_after%s" % (args,))
    true("breakpoint()" not in source("interest.py"), "remove the line with breakpoint() when you have finished")


@step("10.7", "test_mended.py")
def mended():
    both = ("digits.py", "primes.py", "interest.py")
    judge("test_mended.py", "digits.py", [("n // 10", "n / 10", "digit_sum divides with / again")], extra=both[1:])
    judge("test_mended.py", "primes.py", [("return False\n", "return False\n        return True\n",
                                           "is_prime gives its answer after the first divisor again")],
          extra=("digits.py", "interest.py"))
    judge("test_mended.py", "interest.py", [("years + 1", "years", "value_after leaves out the last year again")],
          extra=("digits.py", "primes.py"))


main()
