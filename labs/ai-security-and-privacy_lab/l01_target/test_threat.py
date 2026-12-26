"""Tests of threat.py (Lab 1). Run: make test (or python3 test_threat.py)."""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import threat as TM  # noqa: E402

small = dict(assets=["a", "b"], entry_points=["e1", "e2"],
             threats=[TM.T("T1", "T", "e1", "a", "x", 2, 3, ["c"])])
# 1.4
check_eq(TM.check(small), ["entry point 'e2' has no threat", "asset 'b' has no threat"], "uncovered names listed")
bad = copy.deepcopy(small)
bad["threats"].append(TM.T("T2", "X", "e9", "b", "y", 0, 3, []))
check_eq(TM.check(bad), ["threat T2: unknown entry point 'e9'",
                         "threat T2: STRIDE letter must be one of STRIDE, not 'X'",
                         "threat T2: likelihood and impact must be whole numbers from 1 to 5",
                         "threat T2: no control", "entry point 'e2' has no threat"],
         "every problem of a bad threat, in order")
# 1.5 and 1.6
check_eq(TM.risk(small["threats"][0]), 6, "risk = likelihood x impact")
m = dict(assets=["a"], entry_points=["e"], threats=[TM.T("A", "D", "e", "a", "", 2, 2, ["c"]),
                                                    TM.T("B", "D", "e", "a", "", 3, 3, ["c"]),
                                                    TM.T("C", "D", "e", "a", "", 4, 1, ["c"])])
check_eq([t["id"] for t in TM.ranked(m)], ["B", "A", "C"], "ranked by risk, ties in the order of the ids")
# 1.7
check_eq(TM.check(TM.MODEL), [], "the marketplace's threat model has no problems")
check(len(TM.MODEL["threats"]) >= 6, "at least six threats")
check(len({t["stride"] for t in TM.MODEL["threats"]}) >= 4, "at least four STRIDE categories used")
report("test_threat")
