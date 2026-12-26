"""show_misleading.py (Session 22): six ways a true chart misleads, on the food data; figures in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import misleading as M  # noqa: E402

labplot.setup()
p = labdata.load_release()

# 1. a cut axis
med = p.groupby("food_subgroup", observed=True)["energy_kcal"].median()
v = med[["Biscuits and cakes", "Chocolate products"]]
print("1. median energy: %s; the data differ by %.0f%%" % (v.round(0).to_dict(), 100 * (v.iloc[1] / v.iloc[0] - 1)))
for base in (0, 300, 450, 470):
    print("   bars from %3d: lie factor %5.1f" % (base, M.lie_factor(v.iloc[0], v.iloc[1], base)))
fig = M.bars_two_ways(v, 450, "median energy (kcal per 100 g)")
labplot.save(fig, "cut_axis")

# 2. per serving
t = M.rank_change(p, "sugars")
print("\n2. sugars, the same products ranked two ways (subgroups with 30 or more products):")
print(t.round(1).to_string())
fig, ax = plt.subplots(figsize=(6.4, 6.2))
for name, r in t.iterrows():
    hot = name in ("Sweetened beverages", "Biscuits and cakes", "Milk and yogurt")
    c = M.ORANGE if name == "Sweetened beverages" else (M.BLUE if hot else "#BBBBBB")
    ax.plot([0, 1], [r["rank_100g"], r["rank_serving"]], color=c, marker="o", lw=2.2 if hot else 1)
    ax.text(-0.03, r["rank_100g"], name, ha="right", va="center", fontsize=8, color=c if hot else "#555555")
    ax.text(1.03, r["rank_serving"], name, ha="left", va="center", fontsize=8, color=c if hot else "#555555")
ax.set_xlim(-0.9, 1.9)
ax.set_ylim(len(t) + 0.5, 0.5)
ax.set_xticks([0, 1], ["rank per 100 g", "rank per serving"])
ax.set_yticks([])
ax.grid(False)
for s in ("left", "bottom"):
    ax.spines[s].set_visible(False)
ax.set_title("Sugars: 8th per 100 ml, 1st per serving")
labplot.save(fig, "per_serving")

# 3. two y axes, one axis, and an index
yr = (p.assign(year=p["created"].dt.year)
      .pivot_table(index="year", columns="food_group", values="code", aggfunc="size", observed=True, fill_value=0)
      .loc[2018:2025, ["Sugary snacks", "Milk and dairy products"]])
print("\n3. products added each year:")
print(yr.to_string())
fig = M.dual_axis(yr, "Sugary snacks", "Milk and dairy products", right_lim=(0, 170))
fig.axes[0].set_title("Two y axes: dairy seems to have caught up")
labplot.save(fig, "dual_axis")
fig, ax = plt.subplots(figsize=(6, 3.6))
for col, c in zip(yr.columns, (M.BLUE, M.ORANGE)):
    ax.plot(yr.index, yr[col], color=c, marker="o")
    ax.text(yr.index[-1], yr[col].iloc[-1], "  " + col, color=c, va="center")
ax.set_ylabel("products added")
ax.set_title("One axis, the same unit: snacks about twice dairy")
labplot.save(fig, "one_axis")
fig = M.indexed_chart(yr, 2022)
fig.axes[0].set_title("An index (2022 = 100): dairy grew faster since 2022")
labplot.save(fig, "indexed")
ratio = yr["Sugary snacks"] / yr["Milk and dairy products"]
print("   snacks / dairy each year:", ratio.round(1).tolist())
print("   2025 against 2022: snacks %.1f times, dairy %.1f times" % tuple(yr.loc[2025] / yr.loc[2022]))

# 4. small bases
q = p.dropna(subset=["nova_group"])
p0 = float((q["nova_group"] == 4).mean())
b = q.groupby("brand_key").agg(n=("code", "size"), share=("nova_group", lambda s: float((s == 4).mean())))
top = b.sort_values("share", ascending=False).head(20)
print("\n4. share of NOVA 4 among the products of each brand; overall %.3f, %d brands" % (p0, len(b)))
print("   the 20 'highest' brands have between %d and %d products; %d of them have 3 or fewer"
      % (top["n"].min(), top["n"].max(), int((top["n"] <= 3).sum())))
print("   brands at 0%% or 100%%: %d, of which %d have one product" % (
    int(b["share"].isin([0, 1]).sum()), int((b["share"].isin([0, 1]) & (b["n"] == 1)).sum())))
fig, out = M.funnel_plot(b, p0, "share of NOVA 4 products")
fig.axes[0].set_title("%d of %d brands outside the 95%% limits" % (out, len(b)))
print("   outside the funnel: %d brands, all with %d or more products" % (out, int(b[(b["share"] < M.funnel_limits(
    p0, b["n"])[0]) | (b["share"] > M.funnel_limits(p0, b["n"])[1])]["n"].min())))
labplot.save(fig, "funnel")

# 5. the window
qtr = p.set_index("created").resample("QS")["code"].size()["2019-01":"2026-09"]
w = M.window_changes(qtr, 4)
print("\n5. products added in a quarter, against the same quarter a year before: from %+.0f%% (%s) to %+.0f%% (%s)"
      % (100 * w.min(), w.idxmin().strftime("%Y-%m"), 100 * w.max(), w.idxmax().strftime("%Y-%m")))
print("   latest: %+.0f%% (%s); median of all %d windows: %+.0f%%" % (
    100 * w.iloc[-1], w.index[-1].strftime("%Y-%m"), len(w), 100 * w.median()))
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.bar(w.index, 100 * w, width=60, color=[M.ORANGE if d in (w.idxmin(), w.idxmax()) else "#BBBBBB" for d in w.index])
ax.axhline(0, color="black", lw=0.8)
ax.set_ylabel("change on a year before (%)")
ax.set_title("Pick a quarter, pick a story")
labplot.save(fig, "windows")

# 6. bubbles
g = p["food_group"].value_counts().head(5)
print("\n6. products per group:", g.to_dict())
fig, axs = plt.subplots(1, 2, figsize=(8, 2.8))
for ax, by in zip(axs, ("area", "radius")):
    ax.scatter(np.arange(len(g)), np.zeros(len(g)), s=M.bubble_sizes(g.to_numpy(), 2200, by), color=M.BLUE,
               alpha=0.7)
    ax.set_xticks(np.arange(len(g)), [s.replace(" and ", " &\n") for s in g.index], fontsize=7)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlim(-0.7, len(g) - 0.3)
    ax.set_ylim(-1, 1)
    ax.grid(False)
    ax.set_title("area proportional to the count" if by == "area" else "radius proportional (wrong)")
labplot.save(fig, "bubbles")
r = g.iloc[0] / g.iloc[-1]
print("   largest/smallest = %.2f; drawn by radius the areas differ %.2f times (lie factor %.2f)" % (r, r * r, r + 1))
