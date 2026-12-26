"""plot_pipes.py: the chart of pipebw: the speed of a pipe against the size of each write.
    python3 plot_pipes.py out/pipebw.csv out/pipebw.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

rows = list(csv.DictReader(open(sys.argv[1])))
labplot.setup()
fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.loglog([int(r["chunk"]) for r in rows], [float(r["mb_per_s"]) for r in rows], "o-", base=2)
ax.axvline(65536, color=labplot.PALETTE[3], ls="--", lw=1)
ax.text(65536 * 1.15, ax.get_ylim()[0] * 2, "the pipe holds\n64 KiB", color=labplot.PALETTE[3], fontsize=8)
ax.set_xlabel("bytes in each write")
ax.set_ylabel("MB a second through the pipe")
ax.set_title("A pipe: every write is a system call")
print("wrote", labplot.save(fig, os.path.splitext(os.path.basename(sys.argv[2]))[0], os.path.dirname(sys.argv[2])))
