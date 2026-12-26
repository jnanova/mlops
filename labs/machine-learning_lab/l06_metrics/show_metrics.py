"""show_metrics.py (Lab 6): the confusion matrix, ROC and precision-recall curves of two models, a reliability
diagram."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.metrics import ConfusionMatrixDisplay, PrecisionRecallDisplay, RocCurveDisplay  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import metrics as M  # noqa: E402

labplot.setup()
p = labdata.load_release()
Xa, Xv, ya, yv = M.frames(p)
probs = {n: m.fit(Xa, ya).predict_proba(Xv)[:, 1] for n, m in M.models().items()}
for n, d in M.compare(Xa, ya, Xv, yv).items():
    print(n, {k: round(v, 3) for k, v in d.items()})
print("baselines:", {k: round(v, 3) for k, v in M.baselines(Xa, ya, Xv, yv).items()})
fig, ax = plt.subplots(figsize=(3.6, 3.2))
ConfusionMatrixDisplay(M.confusion(yv, (probs["k-NN"] >= 0.5).astype(int)), display_labels=["not 4", "NOVA 4"]).plot(
    ax=ax, cmap="Blues", colorbar=False)
ax.grid(False)
ax.set_title("k-NN, threshold 0.5")
print(labplot.save(fig, "lab06_confusion"))
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.5))
for (n, pr), c in zip(probs.items(), (0, 3)):
    RocCurveDisplay.from_predictions(yv, pr, name=n, ax=axs[0], curve_kwargs={"color": labplot.PALETTE[c]})
    PrecisionRecallDisplay.from_predictions(yv, pr, name=n, ax=axs[1], curve_kwargs={"color": labplot.PALETTE[c]})
    mean, frac = M.reliability(yv, pr, 10)
    axs[2].plot(mean, frac, marker="o", color=labplot.PALETTE[c], label=n)
axs[0].plot([0, 1], [0, 1], color="#999999", ls="--", lw=1)
axs[1].axhline(yv.mean(), color="#999999", ls="--", lw=1)
axs[2].plot([0, 1], [0, 1], color="#999999", ls="--", lw=1)
axs[0].set_title("ROC")
axs[1].set_title("precision and recall")
axs[2].set_title("reliability")
axs[2].set_xlabel("mean predicted probability")
axs[2].set_ylabel("fraction that is NOVA 4")
axs[2].legend()
for ax in axs:
    ax.set_aspect("equal")
print(labplot.save(fig, "lab06_curves"))
for cfp, cfn in ((1, 1), (5, 1), (1, 5)):
    print("cost of a false alarm %d, of a miss %d: threshold %.2f" % (cfp, cfn,
          M.cheapest_threshold(yv, probs["k-NN"], cfp, cfn)))
print("ROC points by hand:", len(M.roc_by_hand(yv, probs["k-NN"])[0]), "distinct scores", len(np.unique(probs["k-NN"])))
