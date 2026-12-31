"""The checks of Session 12. Run:  python3 check.py   or, for one step,  python3 check.py 12.2"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import equal, judge, load, main, step


@step("12.1", "review.py")
def isbn():
    f = load("review").isbn_ok
    for text, want in [("9781098155438", True), ("9780262542364", True), ("9780306406157", True),
                       ("9780306406158", False), ("9780306406517", False), ("0000000000000", True)]:
        equal(f(text), want, "isbn_ok(%r)" % text)


@step("12.2", "review.py")
def time_text():
    f = load("review").time_text
    for s, want in [(309, "5:09"), (59, "0:59"), (0, "0:00"), (3540, "59:00"), (3600, "1:00:00"), (7509, "2:05:09"), (86399, "23:59:59")]:
        equal(f(s), want, "time_text(%d)" % s)


@step("12.3", "test_fare.py")
def tests():
    judge("test_fare.py", "fare.py", [
        ("raise ValueError(f\"a ride of {km} km\")", "return 0", "a ride of -1 km costs nothing"),
        ("km == 0", "km == -1", "a ride of 0 km costs 30 rupees"),
        ("km - 2", "km - 1", "only the first kilometre is in the first fare"),
        ("whole < further", "whole > further", "a part of a kilometre costs nothing"),
        ("16 * whole", "15 * whole", "a further kilometre costs 15 rupees")])


@step("12.4", "review.py")
def ways():
    f = load("review").ways
    for n, want in [(0, 1), (1, 1), (2, 2), (3, 3), (4, 5), (10, 89), (15, 987)]:
        equal(f(n), want, "ways(%d)" % n)


main()
