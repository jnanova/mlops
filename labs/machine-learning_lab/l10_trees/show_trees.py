"""show_trees.py (Lab 10): a tree of depth 3 drawn and printed, accuracy by depth, the pruning path."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import trees as T  # noqa: E402

labplot.setup()
p = labdata.load_release()
Xa, ya, Xv, yv = T.frames(p)
t3 = T.grade_tree(Xa, ya, 3)
print(export_text(t3, feature_names=T.FEATURES, decimals=2))
fig, ax = plt.subplots(figsize=(12.5, 5.2))
plot_tree(t3, feature_names=T.FEATURES, class_names=list("ABCDE"), filled=True, impurity=False, proportion=True,
          rounded=True, fontsize=7, ax=ax, precision=2, label="none")
print(labplot.save(fig, "lab10_tree_depth3"))
depths = range(1, 16)
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
tr = [T.grade_tree(Xa, ya, d).score(Xa, ya) for d in depths]
va = [T.grade_tree(Xa, ya, d).score(Xv, yv) for d in depths]
axs[0].plot(depths, tr, marker="o", label="training")
axs[0].plot(depths, va, marker="s", label="validation")
axs[0].set_xlabel("max_depth")
axs[0].set_ylabel("accuracy (five grades)")
axs[0].set_title("deeper: memorises")
axs[0].legend()
path = DecisionTreeClassifier(random_state=0).cost_complexity_pruning_path(Xa, ya)
al = path.ccp_alphas[:-1:5]
leaves, vs = [], []
for a in al:
    m = DecisionTreeClassifier(ccp_alpha=a, random_state=0).fit(Xa, ya)
    leaves.append(m.get_n_leaves())
    vs.append(m.score(Xv, yv))
axs[1].plot(leaves, vs, marker=".", color=labplot.PALETTE[2])
axs[1].set_xscale("log")
axs[1].set_xlabel("leaves after pruning (log scale)")
axs[1].set_ylabel("validation accuracy")
axs[1].set_title("pruning: fewer leaves, same accuracy")
print(labplot.save(fig, "lab10_depth_pruning"))
pr = T.pruned_tree(Xa, ya)
print("pruned: %d leaves, validation accuracy %.3f; full: %d leaves, %.3f" % (
    pr.get_n_leaves(), pr.score(Xv, yv), DecisionTreeClassifier(random_state=0).fit(Xa, ya).get_n_leaves(),
    DecisionTreeClassifier(random_state=0).fit(Xa, ya).score(Xv, yv)))
print(T.importances(T.grade_tree(Xa, ya, 6), Xv, yv).round(3).to_string())
