"""show_forests.py (Lab 7): accuracy against the number of trees (one tree, bagging, a forest); the table of
max_features; one tree against three ensembles; what the forest finds important."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.ensemble import RandomForestClassifier  # noqa: E402
from sklearn.inspection import permutation_importance  # noqa: E402

import forests as F  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
p = labdata.load_release()
Xa, ya, Xv, yv = F.frames(p)
print("%d products to fit, %d to validate" % (len(Xa), len(Xv)))
trees, oobs = F.bagged_trees(Xa, ya, 200)
Xvn = np.asarray(Xv, dtype=float)
single = [np.mean(t.predict(Xvn) == yv) for t in trees]
print("one full tree: validation accuracy %.3f on average (from %.3f to %.3f over 200 bootstrap trees)" % (
    np.mean(single), min(single), max(single)))
ns = [1, 2, 5, 10, 20, 50, 100, 200]
bag = [np.mean(F.vote(trees[:n], Xv) == yv) for n in ns]
rf = [RandomForestClassifier(n, random_state=0, n_jobs=-1).fit(Xa, ya).score(Xv, yv) for n in ns]
for n, b, r in zip(ns, bag, rf):
    print("%3d trees: bagging %.3f   random forest %.3f" % (n, b, r))
print("bagging with 200 trees: out-of-bag accuracy %.3f" % F.oob_accuracy(trees, oobs, Xa, ya))
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
axs[0].plot(ns, bag, marker="o", label="bagging (by hand)")
axs[0].plot(ns, rf, marker="s", label="random forest")
axs[0].axhline(np.mean(single), color="grey", ls="--", lw=0.9, label="one tree (mean)")
axs[0].set_xscale("log")
axs[0].set_xlabel("number of trees (log scale)")
axs[0].set_ylabel("validation accuracy")
axs[0].set_title("more trees: never worse")
axs[0].legend(fontsize=8)
t = F.max_features_table(Xa, ya, Xv, yv)
print(t.round(3).to_string())
ax2 = axs[1]
ax2.plot(t.index, t["validation"], marker="o", label="validation accuracy")
ax2.plot(t.index, t["oob"], marker="s", label="out-of-bag accuracy")
ax2.set_xlabel("max_features (6 = bagging)")
ax2.set_ylabel("accuracy")
ax3 = ax2.twinx()
ax3.plot(t.index, t["agreement"], marker="^", color=labplot.PALETTE[3], label="agreement of two trees")
ax3.set_ylabel("agreement", color=labplot.PALETTE[3])
ax3.grid(False)
ax2.set_title("less alike trees, a better vote")
ax2.legend(fontsize=7, loc="lower right")
print(labplot.save(fig, "lab07_trees_and_features"))
print(F.compare(Xa, ya, Xv, yv).round(3).to_string())
f = RandomForestClassifier(300, random_state=0, n_jobs=-1).fit(Xa, ya)
perm = permutation_importance(f, Xv, yv, n_repeats=10, random_state=0)
print(pd.DataFrame({"impurity": f.feature_importances_, "permutation": perm.importances_mean},
                   index=F.FEATURES).sort_values("permutation", ascending=False).round(3).to_string())
