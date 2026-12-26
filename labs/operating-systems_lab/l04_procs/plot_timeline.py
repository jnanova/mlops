"""plot_timeline.py: the timelines of the sweep, one panel for each K, as a Gantt chart.
    python3 plot_timeline.py out/timeline_1.csv out/timeline_2.csv out/timeline_4.csv out/timeline.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

COLOUR = {"ok": labplot.PALETTE[2], "failed": labplot.PALETTE[1], "signal": labplot.PALETTE[3]}
files, out = sys.argv[1:-1], sys.argv[-1]
labplot.setup()
fig, axes = plt.subplots(len(files), 1, figsize=(7.0, 1.6 + 1.5 * len(files)), sharex=True)
for ax, path in zip(axes, files):
    rows = list(csv.DictReader(open(path)))
    k = os.path.splitext(os.path.basename(path))[0].split("_")[-1]
    for r in rows:
        y, s, e = int(r["job"]), float(r["start"]), float(r["end"])
        ax.barh(y, e - s, left=s, height=0.7, color=COLOUR[r["outcome"]])
        ax.text(e + 0.01, y, r["args"].replace("--lr ", "lr ").replace("--fail-at ", "fail at "),
                va="center", fontsize=7)
    total = max(float(r["end"]) for r in rows)
    ax.set_title("at most %s at a time: %.2f s in all" % (k, total), loc="left")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(["job %s" % r["job"] for r in rows], fontsize=7)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
axes[-1].set_xlabel("seconds since the launch")
axes[-1].legend(handles=[Patch(color=COLOUR["ok"], label="exited with status 0"),
                        Patch(color=COLOUR["failed"], label="exited with status 2 (diverged)"),
                        Patch(color=COLOUR["signal"], label="killed by a signal (SIGABRT)")],
               loc="lower right", fontsize=7)
print("wrote", labplot.save(fig, os.path.splitext(os.path.basename(out))[0], os.path.dirname(out)))
