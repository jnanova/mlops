"""plot_speedup.py: the speed-up of knn_parallel against the number of threads, with Amdahl's law.
    python3 plot_speedup.py out/speedup.csv out/speedup.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

rows = list(csv.DictReader(open(sys.argv[1])))
t = [int(r["threads"]) for r in rows]
s = [float(r["speedup"]) for r in rows]
cores = os.cpu_count() or 4
# Amdahl: speed-up = 1 / ((1 - p) + p / n); the parallel fraction p fitted to the measured points up to the cores
best_p, best_err = 0.0, 1e9
for k in range(0, 1001):
    p = k / 1000
    err = sum((1 / ((1 - p) + p / n) - v) ** 2 for n, v in zip(t, s) if n <= cores)
    if err < best_err:
        best_p, best_err = p, err
labplot.setup()
fig, ax = plt.subplots(figsize=(6.5, 4.0))
ax.plot(t, t, "k:", lw=1, label="ideal: n threads, n times as fast")
ax.plot(t, s, "o-", label="measured")
ax.plot(t, [1 / ((1 - best_p) + best_p / min(n, cores)) for n in t], "--", color=labplot.PALETTE[1],
        label="Amdahl's law, p = %.3f, at most %d cores" % (best_p, cores))
ax.axvline(cores, color=labplot.PALETTE[3], lw=1, ls="--")
ax.text(cores + 0.1, 0.6, "%d cores" % cores, color=labplot.PALETTE[3], fontsize=8)
ax.set_xlabel("threads")
ax.set_ylabel("speed-up over one thread")
ax.set_ylim(0, max(max(s), cores) + 0.5)
ax.set_title("k-nearest neighbours of 4799 products: more threads than cores do not help")
ax.legend(loc="upper left", fontsize=8)
print("wrote", labplot.save(fig, os.path.splitext(os.path.basename(sys.argv[2]))[0], os.path.dirname(sys.argv[2])))
