"""plot_bbuf.py: the charts of bbbench: time and waits against the capacity, and time against the workers.
    python3 plot_bbuf.py out          reads out/capacity.csv and out/workers.csv; writes out/bbuf.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

out = sys.argv[1]
cap = list(csv.DictReader(open(os.path.join(out, "capacity.csv"))))
wk = list(csv.DictReader(open(os.path.join(out, "workers.csv"))))
labplot.setup()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.5, 3.6))
c = [int(r["capacity"]) for r in cap]
a1.loglog(c, [1e3 * float(r["seconds"]) for r in cap], "o-", base=2, label="time (ms)")
a1.loglog(c, [max(1, int(r["waits_full"]) + int(r["waits_empty"])) for r in cap], "s:", base=2,
          color=labplot.PALETTE[1], label="waits (full or empty)")
a1.set_xlabel("capacity of the buffer (items)")
a1.set_title("200000 items: a bigger buffer, fewer waits")
a1.legend()
for k, b in enumerate(["1", "256"]):
    rows = [r for r in wk if r["batch"] == b]
    a2.plot([int(r["workers"]) for r in rows], [1e3 * float(r["seconds"]) for r in rows], "os"[k] + "-",
            label="one line an item" if b == "1" else "256 lines an item")
serial = [1e3 * float(r["seconds"]) for r in wk if r["workers"] == "0"][0]
a2.axhline(serial, color="k", ls=":", lw=1, label="serial, no threads")
a2.legend()
a2.set_ylim(bottom=0)
a2.set_xlabel("parsing threads (one more thread reads)")
a2.set_ylabel("milliseconds for the table")
a2.set_title("Parsing the table: batches pay")
print("wrote", labplot.save(fig, "bbuf", out))
