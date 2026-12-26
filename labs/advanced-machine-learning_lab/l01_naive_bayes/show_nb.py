"""show_nb.py (Lab 1): Gaussian naive Bayes on the nutrients, the telling ingredients, and how honest the
probabilities are."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.stats import norm  # noqa: E402
from sklearn.calibration import CalibratedClassifierCV, calibration_curve  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from sklearn.naive_bayes import BernoulliNB, GaussianNB  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import nb  # noqa: E402

labplot.setup()
p = labdata.load_release()
Xa, ya, Xv, yv = nb.frames_nutrients(p)
print("nutrients: %d products to fit, %d to validate; NOVA 4 share %.3f" % (len(Xa), len(Xv), ya.mean()))
for name, X1, X2 in [("GaussianNB", Xa, Xv), ("GaussianNB on log(1 + x)", np.log1p(Xa), np.log1p(Xv))]:
    m = GaussianNB().fit(X1, ya)
    print("%-28s AUC %.3f  accuracy %.3f" % (name, roc_auc_score(yv, m.predict_proba(X2)[:, 1]), m.score(X2, yv)))
lr = LogisticRegression(max_iter=5000).fit(np.log1p(Xa), ya)
print("%-28s AUC %.3f  accuracy %.3f" % ("LogisticRegression, log", roc_auc_score(yv, lr.predict_proba(np.log1p(Xv))[:, 1]),
                                        lr.score(np.log1p(Xv), yv)))

f = nb.gaussian_fit(Xa, ya)
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
for ax, col in zip(axs, ["sugars", "fat"]):
    j = list(Xa.columns).index(col)
    grid = np.linspace(0, Xa[col].quantile(0.99), 300)
    for c, colour, lab in [(0, labplot.PALETTE[2], "NOVA 1 to 3"), (1, labplot.PALETTE[3], "NOVA 4")]:
        ax.hist(Xa[col][ya == c], bins=40, range=(0, grid[-1]), density=True, alpha=0.35, color=colour, label=lab)
        ax.plot(grid, norm.pdf(grid, f["mean"][c, j], np.sqrt(f["var"][c, j])), color=colour, lw=2)
    ax.set_xlabel(col + " (g per 100 g)")
    ax.set_ylabel("density")
    ax.set_title("%s: data and the fitted normals" % col)
axs[0].legend()
print(labplot.save(fig, "lab01_gaussian_fit"))

ing = labdata.load_release("ingredients")
Wa, wa, Wv, wv = nb.frames_words(p, ing)
print("words: %d products to fit, %d to validate, %d ingredients in the vocabulary" % (len(Wa), len(Wv), Wa.shape[1]))
b = nb.bernoulli_fit(Wa, wa)
tw = nb.telling_words(b, 8)
print(tw.round(2).to_string())
fig, ax = plt.subplots(figsize=(7.0, 4.6))
ax.barh(range(len(tw))[::-1], tw.to_numpy(), color=[labplot.PALETTE[3] if v > 0 else labplot.PALETTE[2] for v in tw])
ax.set_yticks(range(len(tw))[::-1], tw.index, fontsize=8)
ax.axvline(0, color="black", lw=0.8)
ax.set_xlabel("log of (share of NOVA 4 lists naming it / share of other lists)")
ax.set_title("the ingredients that tell")
print(labplot.save(fig, "lab01_telling_words"))

print(nb.compare(Wa, wa, Wv, wv).round(3).to_string())
fig, ax = plt.subplots(figsize=(5.0, 4.4))
ax.plot([0, 1], [0, 1], ls="--", color="grey", lw=1)
for name, m in [("BernoulliNB", BernoulliNB()),
                ("BernoulliNB, calibrated", CalibratedClassifierCV(BernoulliNB(), method="isotonic", cv=5)),
                ("LogisticRegression", LogisticRegression(max_iter=2000))]:
    q = m.fit(Wa, wa).predict_proba(Wv)[:, 1]
    fr, mp = calibration_curve(wv, q, n_bins=10, strategy="quantile")
    ax.plot(mp, fr, marker="o", label=name)
ax.set_xlabel("predicted probability of NOVA 4")
ax.set_ylabel("share that are NOVA 4")
ax.set_title("reliability on the validation part")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab01_reliability"))
