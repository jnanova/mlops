"""Tests of app.py (Session 27), without a browser (streamlit.testing). Run: make test (or python3 test_app.py)."""
import logging
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from streamlit.testing.v1 import AppTest  # noqa: E402

import design  # noqa: E402
import filters  # noqa: E402
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402

for name in ("streamlit.runtime.scriptrunner_utils.script_run_context", "streamlit.error_util"):
    logging.getLogger(name).addFilter(lambda record: False)  # quiet: the test reports an error of the app itself
p = labdata.load_release()
at = AppTest.from_file(os.path.join(HERE, "app.py"), default_timeout=60).run()
check_eq(len(at.exception), 0, "the app runs without an error")
if len(at.exception):
    print("the app stopped with: %s" % at.exception[0].value, file=sys.stderr)
    report("test_app")

# 27.4, 27.5
check_eq(at.markdown[0].value, "**Selection:** Sugary snacks and Salty snacks; Nutri-Score a to e",
         "the selection, said")
check_eq(len(at.warning), 0, "no warnings at first")
check_eq(len(at.success), 1, "a note that all is well")
q = filters.filter_products(p, ["Salty snacks", "Sugary snacks"])
check_eq(at.caption[-1].value, "Selection: " + design.median_with_interval(q, "sugars"), "the median under the chart")
at.selectbox[1].set_value("fibre").run()
check_eq([w.value for w in at.warning], design.caveats(q, "fibre"), "a warning about missing fibre")
at.sidebar.text_input[0].input("parle-g").run()
few = filters.filter_products(p, ["Salty snacks", "Sugary snacks"], "e", "parle-g")
check_eq([w.value for w in at.warning], design.caveats(few, "fibre"), "warnings for a few products of one brand")
check(at.markdown[0].value.endswith("names with 'parle-g'"), "the text is said too")
at.sidebar.text_input[0].input("zzzz-no-such-product").run()
check_eq(len(at.exception), 0, "an empty selection does not break the page")
check_eq([w.value for w in at.warning], ["No products are selected."], "and says so")
check_eq(len(at.get("plotly_chart")), 0, "no empty charts")
check("does not show" in at.markdown[-1].value, "the page says what it does not show")

report("test_app")
