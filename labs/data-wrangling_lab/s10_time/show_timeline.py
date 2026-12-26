"""show_timeline.py (Session 10): how Release 1 grew. Saves out/growth.png and out/weekday_hour.png."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import timeline as T  # noqa: E402

p = labdata.load_release()
m = T.added_per_month(p)
print("months: %s to %s (%d); months with no product added: %d"
      % (m.index[0].strftime("%b %Y"), m.index[-1].strftime("%b %Y"), len(m), (m == 0).sum()))
by_year = m.groupby(m.index.year).sum()
print("products added each year:", by_year[by_year.index >= 2019].to_dict())
print("the last six months, with the mean of three:")
print(pd.DataFrame({"added": m, "mean of 3": T.smooth(m, 3).round(1), "total": T.running_total(m)}).tail(6)
      .to_string())
wh = T.weekday_hour(p)
print("\nthe busiest hour (IST): %d:00; the quietest: %d:00" % (wh.sum().idxmax(), wh.sum().idxmin()))
print("first product, UTC and IST:", p["created"].min(), "|", T.in_india_time(p).min())
d = T.days_since_change(p, T.SNAPSHOT)
print("days since the last change: median %d; changed in the last 30 days: %.0f%%"
      % (d.median(), 100 * (d <= 30).mean()))

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
recent = m[m.index >= "2019-01-01"]
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 5.4), sharex=True, height_ratios=[1, 1.2])
ax1.plot(T.running_total(m)[m.index >= "2019-01-01"], color=labplot.PALETTE[0], lw=2)
ax1.set_ylabel("products in all")
ax1.set_title("Release 1 grew from %s products in January 2019 to %s"
              % ("{:,}".format(int(T.running_total(m)["2019-01-01"])), "{:,}".format(len(p))))
ax2.bar(recent.index, recent.to_numpy(), width=25, color="#C8C8C8", label="added in the month")
ax2.plot(T.smooth(m, 6)[m.index >= "2019-01-01"], color=labplot.PALETTE[3], lw=2, label="mean of 6 months")
ax2.set_ylabel("products added")
ax2.legend(loc="upper left")
print("\nsaved", labplot.save(fig, "growth"))

fig, ax = plt.subplots(figsize=(7.4, 3.2))
im = ax.imshow(wh.to_numpy(), cmap="viridis", aspect="auto")
ax.set_yticks(range(7), [d[:3] for d in wh.index])
ax.set_xticks(range(0, 24, 2), ["%02d" % h for h in range(0, 24, 2)])
ax.set_xlabel("hour of the day (Indian Standard Time)")
ax.set_title("When products are added: evenings, every day of the week")
ax.grid(False)
fig.colorbar(im, ax=ax, label="products", shrink=0.9)
print("saved", labplot.save(fig, "weekday_hour"))
