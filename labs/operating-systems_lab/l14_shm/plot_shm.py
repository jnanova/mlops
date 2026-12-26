"""plot_shm.py: the charts of Lab 14: the training loss as batches arrive, and a pipe against the shared ring.
    python3 plot_shm.py out        reads out/loss.csv and out/ringbench.csv; writes out/shm.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

out = sys.argv[1]
loss = list(csv.DictReader(open(os.path.join(out, "loss.csv"))))
rb = list(csv.DictReader(open(os.path.join(out, "ringbench.csv"))))
labplot.setup()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.5, 3.6))
a1.semilogy([int(r["batch"]) for r in loss], [float(r["mse"]) for r in loss], "-", lw=1.2)
a1.set_xlabel("batches of 64 products, from 3 worker processes")
a1.set_ylabel("mean squared error (kcal squared)")
a1.set_title("Training on the batches as they arrive")
labels = ["pipe"] + ["ring of %s" % r["cap"] for r in rb if r["how"] == "ring"]
vals = [float(r["mb_per_s"]) for r in rb]
a2.bar(range(len(vals)), vals, color=[labplot.PALETTE[1]] + [labplot.PALETTE[0]] * (len(vals) - 1))
a2.set_xticks(range(len(vals)))
a2.set_xticklabels(labels, fontsize=8)
a2.set_ylabel("MB a second")
a2.set_title("Batches between processes")
print("wrote", labplot.save(fig, "shm", out))
