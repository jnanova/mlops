"""show_classify.py (Lab 3): nine food groups from the name and the ingredient list: majority class, naive Bayes and
logistic regression; the confusion matrix; what each group's model looks at; how the score grows with the training
set; and a paired bootstrap of the two models. Settings are chosen on val_a and reported on val_b: the test set
stays locked."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

import classify as C  # noqa: E402
import labplot  # noqa: E402
import nlp  # noqa: E402

labplot.setup()
G = nlp.GROUPS
food = nlp.food()
food = food[food["food_group"].isin(G)]
tr, va, vb = (nlp.food_split(food, s) for s in ("train", "val_a", "val_b"))


def text(d):
    return (d["product_name"].fillna("") + ". " + d["ingredients"].fillna("")).tolist()


print("products with one of the nine groups: train %d, val_a %d, val_b %d" % (len(tr), len(va), len(vb)))
print("an example: %r -> %s" % (text(tr)[3][:100], tr["food_group"].iloc[3]))
dtr, dva, dvb = ([C.features(x) for x in text(d)] for d in (tr, va, vb))
vocab = C.vocabulary(dtr, 2)
print("terms in two or more training products: %d (words and word pairs)" % len(vocab))
Xtr, idf = C.tfidf_matrix(dtr, vocab)
Xva, _ = C.tfidf_matrix(dva, vocab, idf)
Xvb, _ = C.tfidf_matrix(dvb, vocab, idf)
Ctr, Cva, Cvb = (C.count_matrix(d, vocab) for d in (dtr, dva, dvb))
ytr, yva, yvb = (d["food_group"].to_numpy() for d in (tr, va, vb))

# 1. Choosing alpha and C on val_a
print("\nchoosing on val_a (macro F1)")
best_a = max((0.01, 0.03, 0.1, 0.3, 1.0), key=lambda a: C.macro_f1(yva, C.predict_nb(C.train_nb(Ctr, ytr, G, a), Cva,
                                                                                      G), G))
for a in (0.01, 0.03, 0.1, 0.3, 1.0):
    print("  naive Bayes alpha %-5g %.4f" % (a, C.macro_f1(yva, C.predict_nb(C.train_nb(Ctr, ytr, G, a), Cva, G), G)))


def lr(c, X=Xtr, y=ytr):
    return LogisticRegression(C=c, max_iter=3000, class_weight="balanced").fit(X, y)


scores = {c: C.macro_f1(yva, lr(c).predict(Xva), G) for c in (1, 3, 10, 30, 100)}
for c, s in scores.items():
    print("  logistic regression C %-4g %.4f" % (c, s))
best_c = max(scores, key=scores.get)
print("chosen: alpha %g, C %g" % (best_a, best_c))

# 2. Reporting on val_b
nb = C.train_nb(Ctr, ytr, G, best_a)
p_nb = C.predict_nb(nb, Cvb, G)
model = lr(best_c)
p_lr = model.predict(Xvb)
major = max(G, key=lambda g: (ytr == g).sum())
p_maj = np.array([major] * len(yvb), dtype=object)
print("\non val_b (%d products)          accuracy   macro F1" % len(yvb))
for name, p in (("majority class (%s)" % major, p_maj), ("naive Bayes", p_nb), ("logistic regression", p_lr)):
    print("  %-30s %8.4f %10.4f" % (name, (p == yvb).mean(), C.macro_f1(yvb, p, G)))

M = C.confusion(yvb, p_lr, G)
fig, ax = plt.subplots(figsize=(6.2, 5.2))
ax.imshow(M / np.maximum(M.sum(axis=1, keepdims=True), 1), cmap="Blues", vmin=0, vmax=1)
for i in range(len(G)):
    for j in range(len(G)):
        if M[i, j]:
            ax.text(j, i, M[i, j], ha="center", va="center", fontsize=8,
                    color="white" if M[i, j] > 0.5 * M[i].sum() else "black")
ax.set_xticks(range(len(G)))
ax.set_xticklabels(G, rotation=45, ha="right")
ax.set_yticks(range(len(G)))
ax.set_yticklabels(G)
ax.set_xlabel("predicted group")
ax.set_ylabel("true group")
ax.grid(False)
ax.set_title("Logistic regression on val_b (shade: share of the row)")
print(labplot.save(fig, "lab03_confusion"))

# 3. What the model looks at
print("\nthe terms with the largest weights in three groups (logistic regression)")
for g in ("Beverages", "Salty snacks", "Milk and dairy products"):
    k = list(model.classes_).index(g)
    print("  %-24s %s" % (g, ", ".join(C.top_features(model.coef_[k], vocab, 8))))
print("\nfive mistakes of logistic regression on val_b")
wrong = np.flatnonzero(p_lr != yvb)
for i in wrong[:5]:
    print("  %-60s true %-22s predicted %s" % (text(vb)[i][:60], yvb[i], p_lr[i]))

# 4. The learning curve
sizes = [100, 200, 400, 800, 1600, len(ytr)]
rng = np.random.default_rng(0)
order = rng.permutation(len(ytr))
curve = {"naive Bayes": [], "logistic regression": []}
for n in sizes:
    idx = order[:n]
    v = C.vocabulary([dtr[i] for i in idx], 2)
    Xn, idf_n = C.tfidf_matrix([dtr[i] for i in idx], v)
    Cn = C.count_matrix([dtr[i] for i in idx], v)
    curve["naive Bayes"].append(C.macro_f1(yvb, C.predict_nb(C.train_nb(Cn, ytr[idx], G, best_a),
                                                             C.count_matrix(dvb, v), G), G))
    curve["logistic regression"].append(C.macro_f1(yvb, lr(best_c, Xn, ytr[idx]).predict(
        C.tfidf_matrix(dvb, v, idf_n)[0]), G))
print("\nmacro F1 on val_b against the number of training products")
print("  %-22s %s" % ("", " ".join("%7d" % n for n in sizes)))
for k, vals in curve.items():
    print("  %-22s %s" % (k, " ".join("%7.3f" % x for x in vals)))
fig, ax = plt.subplots(figsize=(6.0, 3.8))
for k, vals in curve.items():
    ax.plot(sizes, vals, marker="o", label=k)
ax.set_xscale("log")
ax.set_xticks(sizes)
ax.set_xticklabels([str(n) for n in sizes])
ax.xaxis.set_minor_formatter(plt.NullFormatter())
ax.set_xlabel("training products")
ax.set_ylabel("macro F1 on val_b")
ax.set_title("More labelled products, better groups")
ax.legend()
print(labplot.save(fig, "lab03_learning"))
np.save(os.path.join("out", "lab03_curve.npy"), np.array([sizes, curve["naive Bayes"], curve["logistic regression"]]))

# 5. Is logistic regression really better?
d, lo, hi, share = C.paired_bootstrap(yvb, p_lr, p_nb, lambda a, b: C.macro_f1(a, b, G), n=1000)
print("\nlogistic regression minus naive Bayes, macro F1 on val_b: %+.4f; 95%% bootstrap interval %+.4f to %+.4f;"
      " share of resamples with no gain %.3f" % (d, lo, hi, share))
