"""Tests of design.py (Session 27). Run: make test (or python3 test_design.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import design as D  # noqa: E402
import filters  # noqa: E402

p = labdata.load_release()

# 27.1
check_eq(D.describe(["Salty snacks", "Sugary snacks"], "c", "chips"),
         "Salty snacks and Sugary snacks; Nutri-Score a to c; names with 'chips'", "the example")
check_eq(D.describe(["A", "B", "C"]), "A, B and C; Nutri-Score a to e", "three groups")
check_eq(D.describe(["Beverages"], "a"), "Beverages; Nutri-Score a", "one group, grade a")
check_eq(D.describe([]), "no food group; Nutri-Score a to e", "none")

# 27.2
check_eq(D.caveats(p.iloc[:0], "sugars"), ["No products are selected."], "empty")
q = filters.filter_products(p, ["Sugary snacks", "Salty snacks"])
check_eq(D.caveats(q, "sugars"), [], "a big selection with sugars known")
few = filters.filter_products(p, ["Sugary snacks"], "e", "parle-g")
c = D.caveats(few, "sugars")
check(c[0] == "Only %d products: a few more could change these numbers." % len(few), "few products")
check(any(s.startswith("One brand, ") and "makes" in s for s in c), "one brand makes most of them")
fib = D.caveats(q, "fibre")
miss = q["fibre"].isna().mean()
check_eq(fib, ["%.0f%% of these products have no value of fibre; the charts leave them out." % (100 * miss)],
         "fibre is often missing")

# 27.3
s = D.median_with_interval(q, "sugars")
check(s.startswith("median %.1f g per 100 g (95%% interval " % q["sugars"].median()), "the median first")
check(s.endswith("; n = %d)" % q["sugars"].notna().sum()), "n last")
lo, hi = (float(v) for v in s.split("interval ")[1].split(";")[0].split(" to "))
check(lo <= q["sugars"].median() <= hi, "the median inside its interval")
check_eq(D.median_with_interval(q, "sugars"), s, "the seed fixes it")
check_eq(D.median_with_interval(p.iloc[:0], "salt"), "no values of salt", "nothing")
check(" kcal per 100 g" in D.median_with_interval(q, "energy_kcal", "kcal"), "the unit")

report("test_design")
