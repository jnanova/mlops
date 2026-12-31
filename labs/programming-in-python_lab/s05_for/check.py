"""The checks of Session 5. Run:  python3 check.py   or, for one step,  python3 check.py 5.3"""
import os
import re
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import main, run, source, step, true


@step("5.1", "table.py")
def table():
    out = run("table.py", [7], shows=["7 x  1 =    7", "7 x  2 =   14", "7 x 10 =   70"])
    true(out.count("=") == 10, "the table should have 10 lines with an = sign")
    run("table.py", [125], shows=["125 x  8 = 1000"])


@step("5.2", "total.py")
def total():
    for n, s, q in [(10, 55, 385), (1, 1, 1), (100, 5050, 338350), (0, 0, 0)]:
        run("total.py", [n], shows=[s, q])


@step("5.3", "prime.py")
def prime():
    for n in (2, 3, 13, 97, 7919):
        run("prime.py", [n], shows=["prime"], hides=["not"])
    for n, d in [(4, 2), (91, 7), (15, 3), (7917, 3), (49, 7)]:
        run("prime.py", [n], shows=["not", d])


@step("5.4", "staircase.py")
def staircase():
    run("staircase.py", [4], shows=["1 \n1 2 \n1 2 3 \n1 2 3 4"])
    true(run("staircase.py", [6]).count("6") == 1, "with 6 lines, the number 6 appears once")


@step("5.5", "disc.py")
def disc():
    want = ["".join("#" if ((c - 16) / 2) ** 2 + (r - 8) ** 2 <= 49 else "." for c in range(33)) for r in range(17)]
    run("disc.py", lines=want)


@step("5.6", "pi.py")
def pi():
    out = run("pi.py", [100000])
    numbers = [float(x) for x in re.findall(r"-?\d+\.\d+", out)]
    true(numbers and 3.12 < numbers[-1] < 3.16, "with 100000 points the estimate should be between 3.12 and 3.16"
         "\n    it printed: %s" % out.strip()[-80:])


@step("5.7", "descent.py")
def descent():
    out = run("descent.py", shows=[0.6, "5.760000", 1.08, "3.686400", 2.98867, "0.000128"])
    true(len(out.strip().split("\n")) == 25, "the program should print 25 lines, one for each step")
    true("for " in source("descent.py"), "use a for loop")


main()
