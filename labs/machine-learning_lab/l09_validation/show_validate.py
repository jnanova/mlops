"""show_validate.py (Lab 9): fold scores as dots, the effect of brands, the leak, and the grid as a heat map."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.model_selection import GroupKFold, KFold  # noqa: E402
from sklearn.neighbors import KNeighborsClassifier  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import validate as V  # noqa: E402

labplot.setup()
X, y, g = V.frames(labdata.load_release())
rows = []
for k in (1, 5, 15):
    m = make_pipeline(StandardScaler(), KNeighborsClassifier(k))
    for name, cv, gr in (("random folds", KFold(5, shuffle=True, random_state=0), None),
                         ("folds by brand", GroupKFold(5), g)):
        for i, sc in enumerate(V.cv_scores(m, X, y, cv, gr)):
            rows.append({"k": k, "folds": name, "fold": i, "accuracy": sc})
t = pd.DataFrame(rows)
print(t.groupby(["k", "folds"])["accuracy"].agg(["mean", "std"]).round(3))
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4), gridspec_kw={"width_ratios": [1.3, 1]})
ax = axs[0]
for j, (name, c) in enumerate((("random folds", 0), ("folds by brand", 3))):
    sub = t[t["folds"] == name]
    yy = sub["k"].map({1: 0, 5: 1, 15: 2}) + (j - 0.5) * 0.25
    ax.scatter(sub["accuracy"], yy, color=labplot.PALETTE[c], s=22, label=name)
    means = sub.groupby("k")["accuracy"].mean()
    ax.scatter(means.values, np.arange(3) + (j - 0.5) * 0.25, marker="|", s=300, color=labplot.PALETTE[c])
ax.set_yticks([0, 1, 2], ["k = 1", "k = 5", "k = 15"])
ax.set_xlabel("accuracy on each fold (bar: mean)")
ax.set_title("five folds, two ways of making them")
ax.legend(fontsize=8)
gs = V.grid_search(X, y)
r = pd.DataFrame(gs.cv_results_)
heat = r.pivot(index="param_kneighborsclassifier__weights", columns="param_kneighborsclassifier__n_neighbors",
               values="mean_test_score")
ax = axs[1]
im = ax.imshow(heat.values, cmap="Blues", aspect="auto")
ax.set_xticks(range(heat.shape[1]), heat.columns)
ax.set_yticks(range(heat.shape[0]), heat.index)
for i in range(heat.shape[0]):
    for j in range(heat.shape[1]):
        v = heat.values[i, j]
        ax.text(j, i, "%.3f" % v, ha="center", va="center", fontsize=7,
                color="white" if v > heat.values.mean() else "black")
ax.set_xlabel("k")
ax.set_title("grid search: mean CV accuracy")
ax.grid(False)
print(labplot.save(fig, "lab09_validation"))
print("leak:", V.leak_by_selection())
print("grid best:", gs.best_params_, round(gs.best_score_, 3), "nested:", V.nested(X, y).round(3))
