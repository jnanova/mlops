"""show_review3.py (Session 29): the review question answered; the chart in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "s23_uncertainty"))
import labdata  # noqa: E402
import labplot  # noqa: E402
import review3 as R  # noqa: E402
import uncertainty  # noqa: E402

labplot.setup()
p = labdata.load_release()
f = R.high_in(p)
known = f.notna().all(axis=1)
print("products with all four values known: %d of %d" % (known.sum(), len(p)))
print("share high in each nutrient (of those known):")
print(f.mean().round(3).to_string())
G = ["Beverages", "Cereals and potatoes", "Fats and sauces", "Milk and dairy products", "Salty snacks",
     "Sugary snacks"]
s = R.high_count_shares(p, f, G).sort_values(0, ascending=False)
print(s.round(3).to_string())
k = f[known].sum(axis=1)
print("high in 3 or more: %.1f%% of all; in sugary snacks %.1f%%" % (
    100 * (k >= 3).mean(), 100 * (s.loc["Sugary snacks", 3] + s.loc["Sugary snacks", 4])))
fig = R.high_count_chart(s, "Nearly half of sugary snacks are high in 3 of 4")
print("chart_lint:", uncertainty.chart_lint(fig) or "no problems")
labplot.save(fig, "high_counts")
