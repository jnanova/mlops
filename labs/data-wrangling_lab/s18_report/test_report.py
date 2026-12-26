"""Tests of report.py (Session 18). Run: make test (or python3 test_report.py)."""
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import report as R  # noqa: E402

# 18.1
df = pd.DataFrame({"n": [3, 10], "x": [1.234, None], "s": ["a", "b"]}, index=pd.Index(["A", "B"], name="g"))
check_eq(R.md_table(df, 2).split("\n"), ["| g | n | x | s |", "|:--|--:|--:|:--|", "| A | 3 | 1.23 | a |",
                                         "| B | 10 | - | b |"], "a small table")
check_eq(R.md_table(pd.DataFrame({"v": [1.0]})).split("\n")[0], "|  | v |", "an index without a name")

# 18.2
s = R.section("T", "Some text.")
check_eq(s, "## T\n\nSome text.\n", "a section of text")
s = R.section("T", "x", "f.png", df)
check(s.startswith("## T\n\nx\n\n![T](f.png)\n\n| g |") and s.endswith("\n"), "with a figure and a table")

# 18.3
p = labdata.load_release()
with tempfile.TemporaryDirectory() as d:
    path = R.build_report(p, d)
    text = open(path, encoding="utf-8").read()
    check(text.startswith("# " + R.QUESTION), "the question as the title")
    check_eq(re.findall(r"^## (.*)$", text, flags=re.M), ["Salt by subgroup", "Salt in a pack",
                                                          "What the data cannot tell"], "the three sections")
    figs = re.findall(r"!\[[^]]*\]\(([^)]+)\)", text)
    check(len(figs) >= 1 and all(os.path.exists(os.path.join(d, f)) for f in figs), "every figure is there")
    check("419 salty snacks" in text, "the line on the data")
report("test_report")
