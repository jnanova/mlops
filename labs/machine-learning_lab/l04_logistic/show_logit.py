"""show_logit.py (Lab 4): the sigmoid of the fitted scores, the odds ratios, and the grades' confusion table."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import logit as G  # noqa: E402

labplot.setup()
p = labdata.load_release()
Xtr, ytr, Xte, yte = G.frames(p)
m = G.fit_logistic(Xtr, ytr)
o = G.odds_ratios(m, G.FEATURES)
print(o.round(2).to_string())
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.6))
ax = axs[0]
s = m.decision_function(Xte)
jit = np.random.default_rng(0).uniform(-0.04, 0.04, len(yte))
ax.scatter(s, yte + jit, s=5, alpha=0.3, color=labplot.PALETTE[0])
zz = np.linspace(-8, 8, 300)
ax.plot(zz, G.sigmoid(zz), color=labplot.PALETTE[3], lw=2)
ax.set_xlim(-8, 8)
ax.set_xlabel("score w . x + b (log-odds)")
ax.set_ylabel("grade D or E (1) or not (0)")
ax.set_title("test products and the fitted sigmoid")
ax = axs[1]
o2 = o.sort_values()
cols = [labplot.PALETTE[3] if v > 1 else labplot.PALETTE[0] for v in o2.values]
ax.hlines(o2.index, 1, o2.values, color=cols, lw=3)
ax.scatter(o2.values, o2.index, color=cols, s=40, zorder=3)
for v, n in zip(o2.values, o2.index):
    ax.text(v * (1.12 if v > 1 else 1 / 1.12), n, "%.2f" % v, va="center", ha="left" if v > 1 else "right", fontsize=8)
ax.axvline(1, color="black", lw=0.8)
ax.set_xlim(0.1, 60)
ax.set_xscale("log")
ax.set_xlabel("odds ratio per standard deviation of log(1 + x) (log scale)")
ax.set_title("what raises the odds of D or E")
print(labplot.save(fig, "lab04_logistic"))
Xtr5, gtr, Xte5, gte = G.frames(p, target="grade")
g = G.grade_model(Xtr5, gtr)
print(pd.crosstab(pd.Series(gte, name="true"), pd.Series(g.predict(Xte5), name="predicted")))
