"""show_review2.py (Session 24): the three review charts, saved in out/, each checked by chart_lint."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
import labplot  # noqa: E402
import review2 as R  # noqa: E402
import uncertainty  # noqa: E402

labplot.setup()
p = labdata.load_release()
G = ["Beverages", "Cereals and potatoes", "Fats and sauces", "Milk and dairy products", "Salty snacks",
     "Sugary snacks"]
s = R.grade_shares(p, G).sort_values("e")
print("Nutri-Score grades by food group (shares):")
print(s.round(2).to_string())
figs = {"grades": R.grade_chart(s, "Four in five sugary snacks are graded e"),
        "per_serving": R.serving_chart(p, ["Sweetened beverages", "Ice cream", "Milk and yogurt", "Sweets",
                                           "Biscuits and cakes", "Chocolate products", "Unsweetened beverages"],
                                       "A serving of a sweet drink: the most sugar"),
        "growth": R.growth_chart(p, ["Sugary snacks", "Milk and dairy products"], 2018, 2026, 2022,
                                 "Products added each year (2022 = 100)")}
for name, f in figs.items():
    print("%-12s chart_lint: %s" % (name, uncertainty.chart_lint(f) or "no problems"))
    labplot.save(f, name)
