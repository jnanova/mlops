"""plot_super.py: the timeline of the supervisor: each worker's heartbeats, crashes, kills and restarts.
    python3 plot_super.py out/events.csv out/supervisor.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

ev = list(csv.DictReader(open(sys.argv[1])))
names = list(dict.fromkeys(r["name"] for r in sorted(ev, key=lambda r: int(r["child"]))))
STYLE = {   # marker, colour, label
    "start": ("|", labplot.PALETTE[7], "start"),
    "beat": (".", labplot.PALETTE[2], "heartbeat"),
    "silent": ("X", labplot.PALETTE[1], "silent too long: SIGKILL"),
    "crash": ("x", labplot.PALETTE[3], "ended with a failure"),
    "restart": ("^", labplot.PALETTE[0], "restarted"),
    "exit": ("s", labplot.PALETTE[2], "exited with status 0"),
    "term": ("v", labplot.PALETTE[4], "SIGTERM (shutdown)"),
    "kill": ("*", labplot.PALETTE[3], "SIGKILL after the grace period"),
}
labplot.setup()
fig, ax = plt.subplots(figsize=(8.5, 3.6))
seen = set()
for what, (m, col, lab) in STYLE.items():
    rows = [r for r in ev if r["what"] == what]
    if not rows:
        continue
    ax.scatter([float(r["t"]) for r in rows], [names.index(r["name"]) for r in rows], marker=m, color=col,
               s=12 if what == "beat" else 60, label=lab, zorder=3 if what != "beat" else 2)
for k, n in enumerate(names):          # several failures close together: say how many
    fails = [float(r["t"]) for r in ev if r["name"] == n and r["what"] == "crash"]
    if len(fails) > 1 and fails[-1] - fails[0] < 0.2:
        ax.annotate("failed %d times at once\n(out of memory under its limit)" % len(fails), (fails[-1], k),
                    xytext=(12, -4), textcoords="offset points", fontsize=8, va="center")
term = [float(r["t"]) for r in ev if r["what"] == "term"]
if term:
    ax.axvline(min(term), color=labplot.PALETTE[4], ls="--", lw=1)
ax.set_yticks(range(len(names)))
ax.set_yticklabels(["worker " + n for n in names])
ax.invert_yaxis()
ax.set_xlabel("seconds since the supervisor started")
ax.set_title("Five workers under the supervisor")
ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8)
print("wrote", labplot.save(fig, os.path.splitext(os.path.basename(sys.argv[2]))[0], os.path.dirname(sys.argv[2])))
