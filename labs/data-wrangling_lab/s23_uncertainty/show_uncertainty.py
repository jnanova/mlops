"""show_uncertainty.py (Session 23): intervals, a comparison that turns round, and a lint for charts; figures in
out/."""
import itertools
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "s22_misleading"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import uncertainty as U  # noqa: E402

labplot.setup()
p = labdata.load_release()

# 1. one bootstrap, drawn
x = p.loc[p["food_subgroup"] == "Biscuits and cakes", "sugars"].dropna()
bm = U.bootstrap_medians(x)
lo, hi = U.percentile_interval(bm)
print("1. sugars of biscuits and cakes: n = %d, median %.2f g, 95%% interval %.2f to %.2f"
      % (len(x), x.median(), lo, hi))
fig, ax = plt.subplots(figsize=(6, 3.2))
ax.hist(bm, bins=40, color="#BBBBBB")
ax.axvspan(lo, hi, color=U.BLUE, alpha=0.15)
ax.axvline(x.median(), color=U.BLUE)
ax.set_xlabel("median sugars of a resample (g per 100 g)")
ax.set_ylabel("resamples (of 2000)")
ax.set_title("2000 bootstrap medians; the middle 95% shaded")
labplot.save(fig, "bootstrap")

# 2. intervals for every subgroup
t = U.interval_table(p, "sugars", "food_subgroup", min_n=40)
print("\n2. sugars by subgroup, with 95% intervals of the median (subgroups of 40 or more):")
print(t.round(2).to_string())
fig = U.interval_plot(t, "median sugars (g per 100 g), with 95% interval")
labplot.save(fig, "intervals")

# 3. overlapping intervals are not a test
ts = t
found = []
for g1, g2 in itertools.combinations(ts.index, 2):
    a, b = ts.loc[g1], ts.loc[g2]
    if a["lo"] <= b["hi"] and b["lo"] <= a["hi"] and a["median"] != b["median"]:
        x1 = p.loc[p["food_subgroup"] == g1, "sugars"]
        x2 = p.loc[p["food_subgroup"] == g2, "sugars"]
        d, dlo, dhi = U.difference_interval(x2, x1)
        if dlo > 0 or dhi < 0:
            found.append((g1, g2, d, dlo, dhi))
print("\n3. pairs whose intervals overlap, yet the interval of the difference leaves out 0: %d" % len(found))
for g1, g2, d, dlo, dhi in found[:4]:
    print("   %-22s %5.1f [%5.1f, %5.1f]  %-22s %5.1f [%5.1f, %5.1f]  difference %+.1f [%+.1f, %+.1f]" % (
        g1, *ts.loc[g1, ["median", "lo", "hi"]], g2, *ts.loc[g2, ["median", "lo", "hi"]], d, dlo, dhi))

# 4. Simpson's paradox
s = U.simpson_table(p, "salt", 3, 4, "food_group")
print("\n4. median salt, NOVA 3 (a) and NOVA 4 (b):")
print(s.round(3).to_string())
print("   NOVA 4 saltier in %d of %d groups, yet not overall" % (s.drop(index="all")["b_higher"].sum(), len(s) - 1))
m = U.mix_table(p.dropna(subset=["salt"]), "food_group", "nova_group", [3, 4])  # the products of the table
print("   the mix (share of each group in each kind):")
print(m.round(3).to_string())
fig = U.simpson_plot(s, 3, 4, "median salt (g per 100 g)")
fig.axes[0].set_title("NOVA 4 is saltier in 8 of 10 groups, not overall")
labplot.save(fig, "simpson")
fig, ax = plt.subplots(figsize=(6.4, 3.6))
order = m.index[np.argsort(-(m[3] + m[4]).to_numpy())]
yy = np.arange(len(order))
ax.barh(yy - 0.2, m.loc[order, 3], height=0.4, color=U.GREY, label="NOVA 3")
ax.barh(yy + 0.2, m.loc[order, 4], height=0.4, color=U.ORANGE, label="NOVA 4")
ax.set_yticks(yy, order)
ax.invert_yaxis()
ax.set_xlabel("share of the products of the kind")
ax.legend(frameon=False, loc="lower right")
ax.set_title("Why: NOVA 4 is mostly sugary snacks and drinks")
labplot.save(fig, "mix")

# 5. the lint, on Session 22's charts
import misleading as M  # noqa: E402
import pandas as pd  # noqa: E402

print("\n5. chart_lint:")
v = pd.Series({"Biscuits and cakes": 476.0, "Chocolate products": 532.0})
cases = {"bars from a cut axis (S22)": M.bars_two_ways(v, 450, "median energy (kcal per 100 g)"),
         "two y axes (S22)": M.dual_axis(pd.DataFrame({"a": [1, 2, 3], "b": [3, 1, 2]}), "a", "b"),
         "the interval plot above": U.interval_plot(t, "median sugars (g per 100 g), with 95% interval")}
cases["the interval plot above"].axes[0].set_title("Sugars by subgroup")
for name, f in cases.items():
    print("   %-28s %s" % (name, U.chart_lint(f) or "no problems found"))
    plt.close(f)
