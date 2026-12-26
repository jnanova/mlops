"""plot_alloc.py: the charts of the allocator: utilisation and time by trace, and maps of the heap.
    python3 plot_alloc.py out        reads out/replay.csv and out/heap_random_*.csv; writes two charts in out"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

out = sys.argv[1]
rows = list(csv.reader(open(os.path.join(out, "replay.csv"))))
traces = list(dict.fromkeys(r[0] for r in rows))
get = {(r[0], r[1]): r for r in rows}
labplot.setup()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.5, 3.6))
w = 0.38
for k, (pol, col) in enumerate([("first", labplot.PALETTE[0]), ("best", labplot.PALETTE[1])]):
    util = [100 * int(get[t, pol][4]) / int(get[t, pol][5]) for t in traces]
    xs = [i + (k - 0.5) * w for i in range(len(traces))]
    a1.bar(xs, util, w, color=col, label=pol + " fit")
    for x, u in zip(xs, util):
        a1.text(x, u + 1, "%.0f%%" % u, ha="center", fontsize=8)
a1.set_xticks(range(len(traces)))
a1.set_xticklabels(traces)
a1.set_ylim(0, 105)
a1.set_ylabel("utilisation: peak live / peak extent (%)")
a1.set_title("Utilisation: headers, footers and holes")
a1.legend(loc="lower right")
w = 0.26
for k, (pol, col) in enumerate([("first", labplot.PALETTE[0]), ("best", labplot.PALETTE[1]),
                                ("libc", labplot.PALETTE[2])]):
    ms = [float(get[t, pol][6]) for t in traces]
    a2.bar([i + (k - 1) * w for i in range(len(traces))], ms, w, color=col,
           label={"libc": "C library malloc"}.get(pol, pol + " fit"))
a2.set_xticks(range(len(traces)))
a2.set_xticklabels(traces)
a2.set_yscale("log")
a2.set_ylabel("milliseconds for the trace")
a2.set_title("... and an implicit list is slow")
a2.legend(fontsize=8)
print("wrote", labplot.save(fig, "alloc_util", out))

fig, axes = plt.subplots(2, 2, figsize=(8.5, 3.0), gridspec_kw={"width_ratios": [3, 2]})
maps, ext = {}, 0
for pol in ("first", "best"):
    blocks = [(int(r["offset"]), int(r["size"]), r["allocated"] == "1")
              for r in csv.DictReader(open(os.path.join(out, "heap_random_%s.csv" % pol)))]
    maps[pol] = blocks
    ext = max(ext, max(o + s for o, s, a in blocks if a))
ZOOM = 64 * 1024                        # the first 64 KiB, where the blocks can be told apart
for row, pol in enumerate(("first", "best")):
    for col, (end, unit) in enumerate([(ext * 1.05, 1024 * 1024), (ZOOM, 1024)]):
        ax = axes[row][col]
        for o, s, a in maps[pol]:
            if o > end:
                break
            ax.broken_barh([(o / unit, s / unit)], (0, 1), color=labplot.PALETTE[0] if a else "#f2f2f2",
                           edgecolor="none")
        ax.set_xlim(0, end / unit)
        ax.set_yticks([])
        ax.grid(False)
        if col == 0:
            ax.set_ylabel(pol + " fit", rotation=0, ha="right", va="center")
axes[0][0].set_title("The whole heap at the end of the random trace", loc="left", fontsize=10)
axes[0][1].set_title("Its first 64 KiB", loc="left", fontsize=10)
axes[1][0].set_xlabel("offset (MiB)")
axes[1][1].set_xlabel("offset (KiB)")
fig.suptitle("Allocated blocks (blue) and free blocks (light)", fontsize=10)
print("wrote", labplot.save(fig, "heap_map", out))
