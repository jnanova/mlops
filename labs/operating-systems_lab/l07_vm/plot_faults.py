"""plot_faults.py: the chart of faults: page faults and time against the memory touched.
    python3 plot_faults.py out/faults.csv out/faults.png"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

rows = list(csv.DictReader(open(sys.argv[1])))
pages = [int(r["pages"]) for r in rows]
faults = [int(r["faults"]) for r in rows]
us = [1e6 * float(r["seconds"]) / int(r["faults"]) for r in rows]
labplot.setup()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.0, 3.6))
a1.loglog(pages, faults, "o-", label="page faults measured")
a1.loglog(pages, pages, "k:", lw=1, label="one fault a page")
a1.set_xlabel("pages written (4 KiB each)")
a1.set_ylabel("minor page faults")
a1.set_title("One fault for each new page")
a1.legend()
a2.semilogx(pages, us, "s-", color=labplot.PALETTE[1])
a2.set_ylim(0, max(us) * 1.3)
a2.set_xlabel("pages written (4 KiB each)")
a2.set_ylabel("microseconds a fault")
a2.set_title("Each fault costs about the same")
print("wrote", labplot.save(fig, os.path.splitext(os.path.basename(sys.argv[2]))[0], os.path.dirname(sys.argv[2])))
