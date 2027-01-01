"""The checks of Session 9. Run:  python3 check.py   or, for one step,  python3 check.py 9.3
Your test files are judged: they must pass with a right program and fail with programs that have an error."""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import equal, judge, load, main, raises, step


@step("9.1", "test_leap.py")
def test_leap():
    rule = "year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)"
    judge("test_leap.py", "leap.py", [
        (rule, "year % 4 == 0", "every fourth year is a leap year, also 1900"),
        (rule, "year % 4 == 0 and year % 100 != 0", "no full century is a leap year, not even 2000"),
        (rule, "year % 400 == 0", "2024 is no leap year"),
        (rule, "year % 2 == 0 and (year % 100 != 0 or year % 400 == 0)", "2026 is a leap year")])


@step("9.2", "test_grade.py")
def test_grade():
    judge("test_grade.py", "grade.py", [
        ("mark >= 90", "mark > 90", "a mark of 90 gets a B"), ("mark >= 75", "mark > 75", "a mark of 75 gets a C"),
        ("mark >= 60", "mark > 60", "a mark of 60 gets a D"), ("mark >= 40", "mark > 40", "a mark of 40 gets an F"),
        ("mark >= 90", "mark >= 89", "a mark of 89 gets an A"), ("mark >= 75", "mark >= 74", "a mark of 74 gets a B"),
        ("mark >= 60", "mark >= 59", "a mark of 59 gets a C"), ("mark >= 40", "mark >= 39", "a mark of 39 gets a D")])


@step("9.3", "roman.py")
def digit():
    f = load("roman").digit
    for d, want in enumerate(["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]):
        equal(f(d, "I", "V", "X"), want, 'digit(%d, "I", "V", "X")' % d)
    equal(f(9, "C", "D", "M"), "CM", 'digit(9, "C", "D", "M")')


@step("9.4", "roman.py")
def to_roman():
    f = load("roman").to_roman
    for n, want in [(1, "I"), (4, "IV"), (40, "XL"), (90, "XC"), (400, "CD"), (1994, "MCMXCIV"), (2026, "MMXXVI"),
                    (3999, "MMMCMXCIX"), (1000, "M"), (308, "CCCVIII")]:
        equal(f(n), want, "to_roman(%d)" % n)
    raises(ValueError, f, 0)
    raises(ValueError, f, 4000)


@step("9.5", "roman.py")
def from_roman():
    f = load("roman").from_roman
    for text, want in [("I", 1), ("IX", 9), ("XL", 40), ("MCMXCIV", 1994), ("MMMCMXCIX", 3999), ("DCLXVI", 666)]:
        equal(f(text), want, 'from_roman("%s")' % text)


@step("9.6", "test_both_ways.py")
def both_ways():
    judge("test_both_ways.py", "roman.py", [
        ("return 500", "return 501", "the sign D has the value 501"),
        ("return five + one * (d - 5)", "return five + one * (d - 6)", "6 is written V"),
        ("digit(n // 10 % 10", "digit(n // 10 % 9", "the tens digit 9 is lost")])


@step("9.7", "test_prime.py")
def test_prime():
    judge("test_prime.py", "prime.py", [
        ("d * d <= n", "d * d < n", "the squares 4, 9, 25 ... are prime"), ("if n < 2:", "if n < 1:", "1 is prime"),
        ("d = d + 1", "d = d + 2", "only 2, 4, 6 ... are tried as divisors, so 9 is prime"),
        ("n % d == 0", "n % d == 1", "a remainder of 1 is taken for a divisor")])


main()
