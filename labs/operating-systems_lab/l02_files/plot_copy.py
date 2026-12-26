"""plot_copy.py: the chart of bench_copy: time and number of system calls against the size of the buffer.
    python3 plot_copy.py out/copy_times.csv out/copy_times.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

rows = list(csv.DictReader(open(sys.argv[1])))
rw = [r for r in rows if r["method"] == "read/write"]
std = [r for r in rows if r["method"] == "getc/putc"]
b = [int(r["bufsize"]) for r in rw]
t = [float(r["seconds"]) for r in rw]
calls = [int(r["reads"]) + int(r["writes"]) for r in rw]
labplot.setup()
fig, ax = plt.subplots(figsize=(7.0, 4.0))
ax.loglog(b, t, "o-", label="read and write, time")
if std:
    ax.axhline(float(std[0]["seconds"]), color=labplot.PALETTE[3], ls="--", label="getc and putc (stdio), time")
ax.set_xlabel("buffer size (bytes)")
ax.set_ylabel("seconds to copy the table")
ax2 = ax.twinx()
ax2.loglog(b, calls, "s:", color=labplot.PALETTE[1], label="system calls")
ax2.set_ylabel("read and write calls")
ax2.grid(False)
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper right")
ax.set_title("Copying %.1f MB: the cost is in the number of calls" % (os.path.getsize("../data/products.csv") / 1e6))
print("wrote", labplot.save(fig, os.path.splitext(os.path.basename(sys.argv[2]))[0], os.path.dirname(sys.argv[2])))
