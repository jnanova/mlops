"""plot_pool.py: the charts of poolbench: matrix product on the pool, and false sharing.
    python3 plot_pool.py out        reads out/pool.csv and out/sharing.csv; writes out/pool.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

out = sys.argv[1]
pl = list(csv.DictReader(open(os.path.join(out, "pool.csv"))))
sh = list(csv.DictReader(open(os.path.join(out, "sharing.csv"))))
labplot.setup()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.5, 3.6))
a1.plot([int(r["threads"]) for r in pl], [float(r["gflops"]) for r in pl], "o-")
a1.set_ylim(bottom=0)
a1.set_xlabel("threads in the pool")
a1.set_ylabel("GFLOP/s")
a1.set_title("c = a b (n = 768) on a thread pool")
for k, (lay, lab) in enumerate([("packed", "four counters in one cache line"), ("slots", "one cache line each")]):
    rows = [r for r in sh if r["layout"] == lay]
    a2.plot([int(r["threads"]) for r in rows], [1e3 * float(r["seconds"]) for r in rows], "os"[k] + "-", label=lab)
a2.set_ylim(bottom=0)
a2.set_xticks([1, 2, 3, 4])
a2.set_xlabel("threads, each counting in its own counter")
a2.set_ylabel("milliseconds for 5 million each")
a2.set_title("False sharing")
a2.legend()
print("wrote", labplot.save(fig, "pool", out))
