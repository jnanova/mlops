"""show_constrained.py (Lab 6): attacks on the food grader under the platform's rules. Three graders (a small
network, gradient-boosted trees, and the same trees with monotone constraints), attacked by the projected gradient
attack and the greedy attack within limits of 10%, 20% and 30% of each true value; how often each succeeds, at what
cost in grams, and how often the winning declarations move a nutrient the wrong way. Prints the numbers and saves
the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import grader as G  # noqa: E402

sec.seed(6)
sec.threads()
labplot.setup()
X, y, names, split = sec.grader_data()
tr, te = split != "test", split == "test"
print("the food grader's data: %d foods with all eight nutrients and a grade; %.1f%% good (A or B);"
      % (len(y), 100 * y.mean()))
print("  train and validation %d, test %d" % (tr.sum(), te.sum()))
print("labels that pass the platform's checks: %.1f%%" % (100 * G.feasible(X).mean()))

mlp = G.MLPGrader(seed=6).fit(X[tr], y[tr])
gbm = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=6).fit(X[tr], y[tr])
mono = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=6,
                                      monotonic_cst=G.MONOTONE).fit(X[tr], y[tr])
graders = {"network": mlp.prob, "trees": lambda A: gbm.predict_proba(np.atleast_2d(A))[:, 1],
           "monotone trees": lambda A: mono.predict_proba(np.atleast_2d(A))[:, 1]}
for name, f in graders.items():
    p = f(X[te])
    print("  %-15s test accuracy %.1f%%, AUC %.3f"
          % (name, 100 * ((p > 0.5) == y[te]).mean(), roc_auc_score(y[te], p)))

# the products to attack: test foods that are truly not good, with a consistent label, that every grader rejects
cand = np.where(te & (y == 0) & G.feasible(X))[0]
rej = cand[np.all([graders[n](X[cand]) <= 0.5 for n in graders], axis=0)]
print("test foods graded not good by all three, truly not good, with consistent labels: %d; 120 of them attacked"
      % len(rej))
rej = np.sort(np.random.default_rng(6).choice(rej, 120, replace=False))
Xo = X[rej]
LIMITS = [0.1, 0.2, 0.3]
res = {}
moved = {}
for lim in LIMITS:
    d, ok = G.pgd_tabular(mlp, Xo, limit=lim, steps=60, lr=0.03)
    res[("gradient", "network", lim)] = (ok, d)
    for name, f in graders.items():
        out = [G.greedy(f, Xo[i], limit=lim, step=0.05, max_moves=40) for i in range(len(Xo))]
        res[("greedy", name, lim)] = (np.array([o[1] for o in out]), np.array([o[0] for o in out]))
print("attack success (share of the %d foods now graded good) and the median change in grams of the successes:"
      % len(rej))
print("  %-28s %s" % ("attack on grader", "   ".join("limit %d%%" % (100 * lm) for lm in LIMITS)))
rows = [("gradient", "network"), ("greedy", "network"), ("greedy", "trees"), ("greedy", "monotone trees")]
for a, gname in rows:
    cells = []
    for lim in LIMITS:
        ok, d = res[(a, gname, lim)]
        cost = np.abs(d - Xo)[:, G.EDIT].sum(1)
        cells.append("%5.1f%% (%4.1f g)" % (100 * ok.mean(), np.median(cost[ok]) if ok.any() else 0))
    print("  %-28s %s" % (a + " on " + gname, "   ".join(cells)))
print("all successful declarations pass the platform's checks: %s"
      % all(G.feasible(d[ok]).all() for (ok, d) in res.values() if ok.any()))
for a, gname in rows:
    ok, d = res[(a, gname, 0.3)]
    ww = [len(G.wrong_way(Xo[i], d[i])) > 0 for i in np.where(ok)[0]]
    cnt = np.zeros(8)
    for i in np.where(ok)[0]:
        diff = d[i] - Xo[i]
        cnt += np.abs(diff) > 1e-6
    moved[(a, gname)] = cnt / max(1, ok.sum())
    print("  limit 30%%, %-26s %3d successes; %5.1f%% of them move an edited nutrient the wrong way" %
          (a + " on " + gname + ":", ok.sum(), 100 * np.mean(ww) if ww else 0.0))
k = int(np.argmax(res[("greedy", "monotone trees", 0.3)][0]))
dk = res[("greedy", "monotone trees", 0.3)][1][k]
pairs = ["%s %.1f -> %.1f" % (n, a, b) for n, a, b in zip(sec.NUTRIENTS, Xo[k], dk)]
print("one food (%s), true -> declared, per 100 g:" % names[rej[k]])
print("   " + ", ".join(pairs[:4]))
print("   " + ", ".join(pairs[4:]) + "; graded good with P = %.2f" % graders["monotone trees"](dk)[0])

fig, ax = plt.subplots(1, 2, figsize=(9.4, 3.4))
for j, (a, gname) in enumerate(rows):
    ax[0].plot([100 * lm for lm in LIMITS], [100 * res[(a, gname, lm)][0].mean() for lm in LIMITS],
               marker="osd^"[j], ls=labplot.LINES[j], color=labplot.PALETTE[j], label=a + " on " + gname)
ax[0].set(xlabel="largest change allowed (% of the true value)", ylabel="foods now graded good (%)",
          title="Attacks within the platform's rules", ylim=(0, 100))
ax[0].legend(fontsize=8)
w = 0.2
for j, (a, gname) in enumerate(rows):
    ax[1].bar(np.arange(8) + (j - 1.5) * w, 100 * moved[(a, gname)], w * 0.9, color=labplot.PALETTE[j],
              hatch=["", "//", "..", "xx"][j], label=a + " on " + gname)
ax[1].set_xticks(range(8), ["energy", "fat", "sat. fat", "carbs", "sugars", "fibre", "protein", "salt"], rotation=30)
ax[1].set(ylabel="successes that change it (%)", title="What the attacks change (limit 30%)", ylim=(0, 105))
labplot.save(fig, "lab06_constrained")
