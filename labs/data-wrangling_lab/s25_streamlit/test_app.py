"""Tests of app.py (Session 25), without a browser: streamlit.testing runs the script as Streamlit would, and the
test sets the widgets and reads what the page shows. Run: make test (or python3 test_app.py)."""
import logging
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from streamlit.testing.v1 import AppTest  # noqa: E402

for name in ("streamlit.runtime.scriptrunner_utils.script_run_context", "streamlit.error_util"):
    logging.getLogger(name).addFilter(lambda record: False)  # quiet: the test reports an error of the app itself

import filters  # noqa: E402
import labdata  # noqa: E402
from labtest import check_eq, report  # noqa: E402

p = labdata.load_release()
at = AppTest.from_file(os.path.join(HERE, "app.py"), default_timeout=60).run()
check_eq(len(at.exception), 0, "the app runs without an error")
if len(at.exception):
    print("the app stopped with: %s" % at.exception[0].value, file=sys.stderr)
    report("test_app")

# 25.4
check_eq(at.sidebar.multiselect[0].label, "Food groups", "a multiselect in the sidebar")
check_eq(sorted(at.sidebar.multiselect[0].value), ["Salty snacks", "Sugary snacks"], "its default")
check_eq(at.sidebar.select_slider[0].value, "e", "the slider")
check_eq(at.sidebar.text_input[0].label, "Name contains", "the text box")

# 25.5
want = filters.filter_products(p, ["Sugary snacks", "Salty snacks"])
check_eq([m.label for m in at.metric], ["Products", "Median energy", "NOVA 4"], "three numbers")
check_eq(str(at.metric[0].value), str(len(want)), "the count")
at.sidebar.select_slider[0].set_value("b").run()
want = filters.filter_products(p, ["Sugary snacks", "Salty snacks"], "b")
check_eq(str(at.metric[0].value), str(len(want)), "the count follows the slider")
at.sidebar.text_input[0].input("zzzz-no-such-product").run()
check_eq(str(at.metric[0].value), "0", "nothing found")
check_eq(at.metric[1].value, "-", "no median of nothing")
check_eq(len(at.exception), 0, "still no error")
check_eq(at.title[0].value, "Packaged foods in India", "the title")

report("test_app")
