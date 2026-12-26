"""show_features.py (Lab 12): the ladder of feature families, and the test set opened once for the final model."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import accuracy_score, roc_auc_score  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import features as F  # noqa: E402

labplot.setup()
p = labdata.load_release()
train, test, add_cols = F.build_table(p, labdata.load_release("additives"))
tr, va = train_test_split(train, test_size=0.25, stratify=train["y"], random_state=0)
auc = F.ladder(tr, va, add_cols)
labels = ["nutrients", "+ food group", "+ number of additives", "+ additive classes", "+ brand"]
for name, v in zip(labels, auc):
    print("%-24s %.3f" % (name, v))
fig, ax = plt.subplots(figsize=(6.2, 3.2))
ax.hlines(range(5), 0.5, auc, color=labplot.PALETTE[0], lw=2)
ax.scatter(auc, range(5), color=labplot.PALETTE[0], s=40, zorder=3)
for i, v in enumerate(auc):
    ax.text(v + 0.006, i, "%.3f" % v, va="center", fontsize=8)
ax.set_yticks(range(5), labels)
ax.invert_yaxis()
ax.set_xlim(0.5, 1.03)
ax.set_xlabel("validation ROC AUC, NOVA 4")
ax.set_title("each family of features, added in turn")
print(labplot.save(fig, "lab12_ladder"))
print("kept by the L1 penalty:", F.selected_features(tr, add_cols))
final = make_pipeline(F.preprocessor(F.LADDER[4], add_cols), LogisticRegression(max_iter=3000)).fit(train, train["y"])
pr = final.predict_proba(test)[:, 1]
print("test set, opened once: accuracy %.3f, ROC AUC %.3f" % (accuracy_score(test["y"], pr >= 0.5),
                                                              roc_auc_score(test["y"], pr)))
