"""The checks of Session 29. Run:  python3 check.py   or, for one step,  python3 check.py 29.3"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, raises, step, true

try:
    import numpy as np
except ModuleNotFoundError:
    sys.exit("NumPy is not installed here. Activate your virtual environment, then: python3 -m pip install numpy")

F = "cricket.py"


@step("29.1", F)
def overs_text():
    f = load("cricket").overs_text
    for b, want in [(75, "12.3"), (6, "1.0"), (0, "0.0"), (5, "0.5"), (120, "20.0")]:
        equal(f(b), want, "overs_text(%d)" % b)


@step("29.2", F)
def read_scores():
    f = load("cricket").read_scores
    s = f("scores.csv")
    equal(sorted(s), ["Anil", "Bhavna", "Chitra", "Dinesh", "Esha"], "the players, sorted")
    equal(s["Chitra"][:2], [(7, 14, False), (18, 17, True)], "the first two innings of Chitra")
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "s.csv")
        with open(path, "w", encoding="utf-8") as g:
            g.write("match,player,runs,balls,out\n1,Zoya,12,9,yes\n2,Zoya,0,1,no\n2,Om,3,4,yes\n")
        equal(f(path), {"Zoya": [(12, 9, True), (0, 1, False)], "Om": [(3, 4, True)]}, "read_scores of a small file")


@step("29.3", F)
def average():
    f = load("cricket").average
    close(f([(30, 20, True), (12, 10, False), (18, 9, True)]), 30, "average of 30 (out), 12 (not out) and 18 (out)")
    equal(f([(4, 5, False)]), None, "average of 4 (not out)")
    close(f([(0, 1, True)]), 0, "average of 0 (out)")


@step("29.4", F)
def scoreboard():
    m = load("cricket")
    a, b = m.Scoreboard(), m.Scoreboard()
    for r in (4, 0, 6, 1, 1, 0, 2):
        a.add(r)
    equal((a.runs, a.balls), (14, 7), "runs and balls after 4, 0, 6, 1, 1, 0, 2")
    equal((b.runs, b.balls), (0, 0), "runs and balls of another scoreboard")
    raises(ValueError, a.add, 7)
    raises(ValueError, a.add, -1)
    equal((a.runs, a.balls), (14, 7), "runs and balls after two refused calls")
    true(not repr(a).startswith("<"), "there is no method __repr__ yet: the object is shown as %r" % a)
    m.overs_text = lambda balls: "%d.%d" % (balls // 6, balls % 6)          # this step does not depend on step 29.1
    equal(repr(a), "14 in 1.1 overs", "the scoreboard as text")


@step("29.5", F)
def strike_rates():
    f = load("cricket").strike_rates
    got = f(np.array([50, 0, 30]), np.array([40, 0, 20]))
    true(isinstance(got, np.ndarray), "strike_rates should return an array, but it returned %s" % type(got).__name__)
    true(not np.isnan(got).any(), "strike_rates has a nan: a player who faced no ball should get 0")
    close(got.tolist(), [125, 0, 150], "strike_rates([50, 0, 30], [40, 0, 20])")


main()
