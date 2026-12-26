"""show_neighbours.py (Lab 5): accuracy against k, and the products nearest to a biscuit."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import neighbours as N  # noqa: E402

labplot.setup()
p = labdata.load_release()
Xtr, ytr, Xte, yte = N.frames(p)
Xa, Xv, ya, yv = train_test_split(Xtr, ytr, test_size=0.25, stratify=ytr, random_state=0)
print("raw and scaled (k = 5): %.3f, %.3f" % N.raw_and_scaled(Xa, ya, Xv, yv, 5))
ks = [1, 3, 5, 7, 9, 15, 21, 31, 51, 75, 101, 151]
acc = N.accuracy_by_k(Xa, ya, Xv, yv, ks)
print(acc.round(3).to_string())
fig, ax = plt.subplots(figsize=(5.8, 3.4))
ax.plot(acc.index, acc.values, marker="o")
ax.axhline(yv.mean(), color="#999999", ls="--", lw=1)
ax.text(150, yv.mean() + 0.005, "always 'NOVA 4'", ha="right", va="bottom", fontsize=8, color="#555555")
ax.set_xscale("log")
ax.set_xlabel("k (number of neighbours, log scale)")
ax.set_ylabel("validation accuracy")
ax.set_title("small k: noisy; large k: blurred")
print(labplot.save(fig, "lab05_accuracy_by_k"))
print(N.similar_products(p, "8901719100956", 8).to_string(index=False))
