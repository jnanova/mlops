"""check_project.py (Session 28): checks a mini-project folder before its demonstration.

    python3 check_project.py PROJECT_FOLDER

Prints one line per check and "READY" if all pass. It checks the form of the project, not its quality."""
import importlib.util
import logging
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), os.path.join(HERE, "..", "s23_uncertainty")]
SECTIONS = ["## Question", "## Data", "## Findings", "## Limits"]


def main(folder):
    ok = True

    def say(good, what):
        nonlocal ok
        ok &= bool(good)
        print("%-4s %s" % ("ok" if good else "FIX", what))

    report = os.path.join(folder, "report.md")
    text = open(report, encoding="utf-8").read() if os.path.exists(report) else ""
    say(text, "report.md exists")
    for s in SECTIONS:
        say(re.search("^" + re.escape(s) + r"\b", text, re.M), "report.md has the section '%s'" % s)
    for png in re.findall(r"\]\((figures/[^)]+\.png)\)", text):
        say(os.path.exists(os.path.join(folder, png)), "%s exists" % png)

    sys.path.insert(0, os.path.abspath(folder))
    import matplotlib
    matplotlib.use("Agg")
    import uncertainty
    try:
        spec = importlib.util.spec_from_file_location("figures", os.path.join(folder, "figures.py"))
        figures = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(figures)
        charts = figures.FIGURES
        say(3 <= len(charts) <= 5, "figures.py names 3 to 5 charts (%d)" % len(charts))
        for name, make in charts.items():
            problems = uncertainty.chart_lint(make())
            say(not problems, "chart %s passes chart_lint%s" % (name, ": " + "; ".join(problems) if problems else ""))
    except Exception as e:  # noqa: BLE001  (any error in the student's file is reported, not raised)
        say(False, "figures.py runs (%s: %s)" % (type(e).__name__, e))

    app = os.path.join(folder, "app.py")
    if os.path.exists(app):
        from streamlit.testing.v1 import AppTest
        logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context").setLevel(logging.ERROR)
        at = AppTest.from_file(os.path.abspath(app), default_timeout=120).run()
        say(not at.exception, "app.py runs without an error" + ("" if not at.exception else
                                                                ": %s" % at.exception[0].value))
    else:
        say(False, "app.py exists")
    print("READY" if ok else "NOT READY: fix the lines marked FIX")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 check_project.py PROJECT_FOLDER")
    raise SystemExit(main(sys.argv[1]))
