"""The checks of Session 11. Run:  python3 check.py   or, for one step,  python3 check.py 11.5"""
import contextlib
import io
import math
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, step, true

F = "recursion.py"


@step("11.1", F)
def factorial():
    f = load("recursion").factorial
    for n in (0, 1, 5, 20):
        equal(f(n), math.factorial(n), "factorial(%d)" % n)


class Counted:
    """A number that counts how often it is multiplied."""
    times = 0

    def __init__(self, v):
        self.v = v

    def __mul__(self, other):
        Counted.times += 1
        return Counted(self.v * (other.v if isinstance(other, Counted) else other))

    __rmul__ = __mul__


@step("11.2", F)
def power():
    f = load("recursion").power
    for x, n in [(2, 10), (3, 0), (2, 1), (7, 13), (-2, 5)]:
        equal(f(x, n), x ** n, "power(%d, %d)" % (x, n))
    close(f(1.5, 6), 1.5 ** 6, "power(1.5, 6)")
    Counted.times = 0
    equal(f(Counted(2), 1000).v, 2 ** 1000, "power(2, 1000)")
    true(Counted.times <= 20, "power(2, 1000) needs %d multiplications; with the half only once it needs fewer than 20"
         % Counted.times)


@step("11.3", F)
def gcd():
    f = load("recursion").gcd
    for a, b in [(84, 36), (36, 84), (17, 5), (12, 0), (0, 7), (10**12, 10**8 + 7)]:
        equal(f(a, b), math.gcd(a, b), "gcd(%d, %d)" % (a, b))


@step("11.4", F)
def binary():
    f = load("recursion").binary
    for n in (0, 1, 2, 5, 13, 255, 2026):
        equal(f(n), format(n, "b"), "binary(%d)" % n)


@step("11.5", F)
def hanoi():
    f = load("recursion").hanoi
    for n in range(0, 7):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            moves = f(n, "A", "C", "B")
        equal(moves, 2 ** n - 1, "the result of hanoi(%d, ...)" % n)
        pegs = {"A": list(range(n, 0, -1)), "B": [], "C": []}
        lines = [l for l in out.getvalue().split("\n") if l.strip()]
        equal(len(lines), 2 ** n - 1, "the number of moves printed for %d discs" % n)
        for l in lines:
            a, _, b = l.split()
            true(pegs[a], "%d discs: the move %s takes a disc from an empty peg" % (n, l))
            disc = pegs[a].pop()
            true(not pegs[b] or pegs[b][-1] > disc, "%d discs: the move %s puts a disc on a smaller one" % (n, l))
            pegs[b].append(disc)
        equal(pegs["C"], list(range(n, 0, -1)), "the goal peg after the moves for %d discs" % n)


@step("11.6", F)
def fib_calls():
    f = load("recursion").fib_calls
    for n, want in [(0, 1), (1, 1), (2, 3), (5, 15), (10, 177), (20, 21891)]:
        equal(f(n), want, "fib_calls(%d)" % n)


@step("11.7", F)
def carpet():
    f = load("recursion").in_carpet
    got = ["".join("#" if f(r, c) else "." for c in range(9)) for r in range(9)]
    want = ["#########", "#.##.##.#", "#########", "###...###", "#.#...#.#", "###...###", "#########", "#.##.##.#", "#########"]
    for r in range(9):
        equal(got[r], want[r], "row %d of the carpet with 9 columns" % r)
    equal(sum(f(r, c) for r in range(27) for c in range(27)), 512, "the number of points of the carpet of 27 by 27")


main()
