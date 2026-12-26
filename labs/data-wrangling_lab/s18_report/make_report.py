"""make_report.py (Session 18): writes the report of report.py into out/ and prints it."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
import report as R  # noqa: E402

path = R.build_report(labdata.load_release(), "out")
print(open(path, encoding="utf-8").read())
print("written:", path, "and", ", ".join(sorted(os.listdir("out/figures"))))
