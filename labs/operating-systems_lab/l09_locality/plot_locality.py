"""plot_locality.py: the charts of cachebench: the cost of a stride, and matrix multiplication in three orders.
    python3 plot_locality.py out        reads out/stride.csv and out/matmul.csv; writes out/locality.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

out = sys.argv[1]
st = list(csv.DictReader(open(os.path.join(out, "stride.csv"))))
mm = list(csv.DictReader(open(os.path.join(out, "matmul.csv"))))
labplot.setup()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.5, 3.6))
xs = [int(r["stride_bytes"]) for r in st]
a1.semilogx(xs, [float(r["ns_per_access"]) for r in st], "o-", base=2)
a1.axvline(64, color=labplot.PALETTE[3], ls="--", lw=1)
a1.text(64 * 1.1, a1.get_ylim()[1] * 0.92, "64 B: one cache line", color=labplot.PALETTE[3], fontsize=8)
a1.axvline(4096, color=labplot.PALETTE[1], ls="--", lw=1)
a1.text(4096 * 1.1, a1.get_ylim()[1] * 0.80, "4 KiB:\none page", color=labplot.PALETTE[1], fontsize=8)
a1.set_xlabel("stride (bytes between two reads)")
a1.set_ylabel("nanoseconds a read")
a1.set_title("Reading 64 MiB with a stride")
for k, order in enumerate(["ijk", "ikj", "blocked"]):
    rows = [r for r in mm if r["order"] == order]
    a2.plot([int(r["n"]) for r in rows], [float(r["gflops"]) for r in rows], "os^"[k] + "-",
            label={"blocked": "blocked (64 x 64)"}.get(order, "loops " + order))
a2.set_xlabel("n (the matrices are n x n)")
a2.set_ylabel("GFLOP/s")
a2.set_ylim(bottom=0)
a2.set_title("Matrix product: the loop order")
a2.legend()
print("wrote", labplot.save(fig, "locality", out))
