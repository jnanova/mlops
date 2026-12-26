"""Tests of classify.py (Lab 3). Run: make test (or python3 test_classify.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.metrics import confusion_matrix, f1_score  # noqa: E402
from sklearn.naive_bayes import MultinomialNB  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import classify as C  # noqa: E402

texts = ["Wheat flour, sugar, salt.", "Sugar, cocoa butter, milk solids", "Rice flour, salt, chilli",
         "Milk, sugar, cardamom", "Wheat flour, palm oil, salt", "Mango pulp, sugar, water", "Toned milk"]
y = ["Cereals", "Sweets", "Snacks", "Milk", "Cereals", "Drinks", "Milk"]
classes = ["Cereals", "Drinks", "Milk", "Snacks", "Sweets"]

# 3.1
check_eq(C.features("Wheat flour, salt"), ["wheat", "flour", "salt", "wheat flour", "flour salt"], "words then pairs")
check_eq(C.features("E-322 (soya)"), ["e", "soya", "e soya"], "only letters make words")
check_eq(C.features(""), [], "nothing")

# 3.2
docs = [C.features(t) for t in texts]
v = C.vocabulary(docs, 2)
check_eq(list(v), sorted(v), "sorted")
check("sugar" in v and "wheat flour" in v and "cocoa" not in v, "terms in two or more lists only")
check_eq(set(v.values()), set(range(len(v))), "columns 0 to V - 1")
check_eq(len(C.vocabulary(docs, 1)), len({t for d in docs for t in d}), "min_df 1 keeps every term")

# 3.3, 3.4
Cm = C.count_matrix(docs, v)
check_eq(Cm.shape, (7, len(v)), "the shape")
check_eq(Cm[0, v["salt"]], 1.0, "salt once in the first list")
check_eq(C.count_matrix([["salt", "salt", "zzz"]], v)[0, v["salt"]], 2.0, "a repeated term counts twice; unknown out")
X, idf = C.tfidf_matrix(docs, v)
sk = TfidfVectorizer(analyzer=C.features, min_df=2)
Xs = sk.fit_transform(texts)
check(list(sk.get_feature_names_out()) == list(v), "the same columns as scikit-learn")
check(np.allclose(idf, sk.idf_), "the same idf")
check(np.allclose(X.toarray(), Xs.toarray()), "the same TF-IDF matrix")
Xn, _ = C.tfidf_matrix([["nothing", "known"]], v, idf)
check(Xn.nnz == 0, "a document with no known term is a row of zeros")

# 3.5, 3.6
m = C.train_nb(Cm, y, classes)
nb = MultinomialNB(alpha=1.0).fit(Cm, y)
check(np.allclose(m[0], nb.class_log_prior_) and np.allclose(m[1], nb.feature_log_prob_), "the same as MultinomialNB")
check_eq(list(C.predict_nb(m, Cm, classes)), list(nb.predict(Cm)), "the same predictions")
m2 = C.train_nb(Cm, y, classes, alpha=0.1)
check(np.allclose(m2[1], MultinomialNB(alpha=0.1).fit(Cm, y).feature_log_prob_), "alpha = 0.1")
m3 = C.train_nb(Cm, y, classes + ["Oils"])
check(m3[0][-1] == -np.inf and "Oils" not in set(C.predict_nb(m3, Cm, classes + ["Oils"])), "a class with no rows")

# 3.7, 3.8
t = ["a", "a", "b", "b", "c", "c"]
p = ["a", "b", "b", "b", "a", "c"]
check(np.array_equal(C.confusion(t, p, ["a", "b", "c"]), confusion_matrix(t, p, labels=["a", "b", "c"])),
      "the confusion matrix")
check(abs(C.macro_f1(t, p, ["a", "b", "c"]) - f1_score(t, p, average="macro")) < 1e-12, "macro F1")
check_eq(C.macro_f1(["a", "b"], ["b", "b"], ["a", "b"]), (0 + 2 / 3) / 2, "a class never predicted right has F1 0")

# 3.9
check_eq(C.top_features(np.array([0.1, 3.0, -2.0, 0.5]), {"a": 0, "b": 1, "c": 2, "d": 3}, 2), ["b", "d"], "top 2")

# 3.10
yy = ["x"] * 50 + ["y"] * 50
good = list(yy)
bad = ["x"] * 100
d, lo, hi, share = C.paired_bootstrap(yy, good, bad, lambda a, b: float(np.mean(a == b)), n=200)
check(abs(d - 0.5) < 1e-12 and 0.35 < lo < d < hi < 0.65 and share == 0, "a clear win")
d, lo, hi, share = C.paired_bootstrap(yy, good, good, lambda a, b: float(np.mean(a == b)), n=50)
check(d == 0 and lo == 0 and hi == 0 and share == 1, "the same predictions: no difference")
check_eq(C.paired_bootstrap(yy, good, bad, lambda a, b: float(np.mean(a == b)), n=100, seed=3),
         C.paired_bootstrap(yy, good, bad, lambda a, b: float(np.mean(a == b)), n=100, seed=3), "the same seed")

report("test_classify")
