"""show_finetune.py (Lab 11): what foodbert learnt by filling in blanks; then the nine food groups of Lab 3 again:
a linear layer on the frozen encoder, the whole of foodbert fine-tuned, the same network trained from scratch, and
TF-IDF with logistic regression, at four sizes of training set."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import f1_score  # noqa: E402

import finetune as F  # noqa: E402
import labplot  # noqa: E402
import nlp  # noqa: E402

labplot.setup()
dev = nlp.device()
print(nlp.show_device(dev))

# 1. Filling in the blank
mlm, tok = nlp.load_bert("foodbert", kind="mlm")
print("foodbert: %d parameters (with its head for masked words)" % nlp.count_params(mlm))
for text in ("Ingredients: wheat [MASK], sugar, edible vegetable oil", "Food group: Milk and [MASK] products",
             "Processing: NOVA group 4 (ultra-[MASK])", "Brand: [MASK]\nFood group: Beverages (Tea)"):
    print("%-58s %s" % (text.replace("\n", " | "), ", ".join("%s %.2f" % x for x in F.fill_mask(mlm, tok, text, 4))))

# 2. The food groups
G = nlp.GROUPS
food = nlp.food()
food = food[food["food_group"].isin(G)]
tr, vb = nlp.food_split(food, "train"), nlp.food_split(food, "val_b")


def text(d):
    return (d["product_name"].fillna("") + ". " + d["ingredients"].fillna("")).tolist()


Xtr, Xvb = text(tr), text(vb)
ytr = [G.index(g) for g in tr["food_group"]]
yvb = [G.index(g) for g in vb["food_group"]]
rng = np.random.default_rng(0)
order = rng.permutation(len(Xtr))
sizes = [100, 400, 1600, len(Xtr)]
res = {"TF-IDF + logistic regression": [], "foodbert, frozen + linear": [], "same network from scratch": [],
       "foodbert fine-tuned": []}
for n in sizes:
    idx = order[:n]
    Xs, ys = [Xtr[i] for i in idx], [ytr[i] for i in idx]
    epochs = max(3, int(np.ceil(60 * 32 / n)))                  # at least 60 steps of 32
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2 if n > 200 else 1)
    lr = LogisticRegression(C=30, max_iter=3000, class_weight="balanced").fit(vec.fit_transform(Xs), ys)
    res["TF-IDF + logistic regression"].append(f1_score(yvb, lr.predict(vec.transform(Xvb)), average="macro",
                                                        labels=range(len(G))))
    for name, pre, train_enc, lrate, head_lr in (("foodbert, frozen + linear", True, False, 0.0, 1e-2),
                                                 ("same network from scratch", False, True, 3e-4, 1e-3),
                                                 ("foodbert fine-tuned", True, True, 3e-4, 1e-3)):
        enc, _ = nlp.load_bert("foodbert")
        if not pre:
            enc = F.from_scratch(enc, seed=0)
        nlp.seed(0)
        clf = F.Classifier(enc, len(G)).to(dev)
        with nlp.Timer() as t:
            F.fine_tune(clf, tok, Xs, ys, epochs=epochs, batch=32, lr=lrate, head_lr=head_lr,
                        train_encoder=train_enc, device=dev)
        res[name].append(f1_score(yvb, F.predict(clf, tok, Xvb, device=dev), average="macro", labels=range(len(G))))
        print("n = %4d, %-28s macro F1 %.3f  (%d epochs, %.0f s)" % (n, name, res[name][-1], epochs, t.seconds))
    print("n = %4d, %-28s macro F1 %.3f" % (n, "TF-IDF + logistic regression", res["TF-IDF + logistic regression"][-1]))

print("\nmacro F1 on val_b (%d products)" % len(yvb))
print("%-30s %s" % ("training products", " ".join("%7d" % n for n in sizes)))
for name, v in res.items():
    print("%-30s %s" % (name, " ".join("%7.3f" % x for x in v)))
fig, ax = plt.subplots(figsize=(6.4, 4.0))
for (name, v), mk in zip(res.items(), "osD^"):
    ax.plot(sizes, v, marker=mk, label=name)
ax.set_xscale("log")
ax.set_xticks(sizes)
ax.set_xticklabels([str(n) for n in sizes])
ax.xaxis.set_minor_formatter(plt.NullFormatter())
ax.set_xlabel("training products")
ax.set_ylabel("macro F1 on val_b")
ax.set_title("Four classifiers of the food group, by the number of labelled products")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab11_learning"))
