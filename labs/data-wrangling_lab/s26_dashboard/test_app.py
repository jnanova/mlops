"""Tests of app.py (Session 26), without a browser (streamlit.testing). Run: make test (or python3 test_app.py)."""
import logging
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from streamlit.testing.v1 import AppTest  # noqa: E402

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

check_eq([t.label for t in at.tabs], ["Chart", "Table", "About the data"], "three tabs")
# 26.5
check_eq([s.label for s in at.selectbox], ["x", "y", "Compare with all products"], "three selectboxes")
check_eq([s.value for s in at.selectbox], ["carbohydrates", "fat", "sugars"], "their defaults")
charts = at.get("plotly_chart")
check_eq(len(charts), 2, "two charts")
at.selectbox[1].set_value("salt").run()
check_eq(len(at.exception), 0, "a new y runs")
check('"salt (g per 100 g)"' in at.get("plotly_chart")[0].proto.spec, "the chart follows the y box")
# 26.6
check_eq(len(at.dataframe), 2, "two tables")
check_eq(len(at.get("download_button")), 1, "a download button")
check("ODbL" in at.markdown[-1].value, "the licence is said")
at.sidebar.multiselect[0].set_value(["Beverages"]).run()
check_eq(len(at.exception), 0, "another group runs")
check(at.caption[0].value.startswith("%d products" % int(
    ((p["food_group"] == "Beverages") & p["nutriscore_grade"].notna()).sum())), "the caption counts them")
at.sidebar.text_input[0].input("zzzz-no-such-product").run()
check_eq(len(at.exception), 0, "an empty selection does not break the page")

report("test_app")
