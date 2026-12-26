"""show_design.py (Session 27): what the dashboard says about five selections, without a browser: the selection in
words, its warnings, and a median with its interval."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import design as D  # noqa: E402
import filters  # noqa: E402
import labdata  # noqa: E402

p = labdata.load_release()
SELECTIONS = [(["Sugary snacks", "Salty snacks"], "e", "", "sugars"),
              (["Sugary snacks"], "e", "parle", "sugars"),
              (["Baby foods and milks"], "e", "", "fibre"),
              (["Beverages"], "e", "", "fibre"),
              (["Fats and sauces"], "a", "", "salt")]
for groups, worst, text, col in SELECTIONS:
    q = filters.filter_products(p, groups, worst, text)
    print("Selection: %s  (%d products; chart of %s)" % (D.describe(groups, worst, text), len(q), col))
    for c in D.caveats(q, col) or ["No warnings for this selection."]:
        print("   - " + c)
    print("   " + D.median_with_interval(q, col))
