"""Tests of nb.py (Lab 1). Run: make test (or python3 test_nb.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.naive_bayes import BernoulliNB, GaussianNB  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import nb  # noqa: E402

p = labdata.load_release()
Xa, ya, Xv, yv = nb.frames_nutrients(p)
check_eq(len(Xa) + len(Xv), 2528, "the training products with a NOVA group and seven nutrients")

# 1.1
f = nb.gaussian_fit(Xa, ya)
sk = GaussianNB().fit(Xa, ya)
check(list(f["classes"]) == [0, 1] and abs(f["prior"].sum() - 1) < 1e-12, "two classes, priors that sum to 1")
check(np.allclose(f["mean"], sk.theta_) and np.allclose(f["var"], sk.var_), "the same means and variances as GaussianNB")

# 1.2, 1.3
lj = nb.gaussian_log_joint(f, Xv)
check_eq(lj.shape, (len(Xv), 2), "one column for each class")
post = nb.posterior(lj)
check(np.allclose(post.sum(axis=1), 1), "posteriors sum to 1")
check(np.allclose(post, sk.predict_proba(Xv), atol=1e-6), "the same posteriors as GaussianNB")
check(np.allclose(nb.posterior(np.array([[-1000.0, -1001.0]])), [[1 / (1 + np.exp(-1)), 1 / (1 + np.e)]]),
      "no underflow: log joints of -1000 still work")

# 1.4, 1.5
ing = labdata.load_release("ingredients")
Wa, wa, Wv, wv = nb.frames_words(p, ing)
check(Wa.shape[1] > 150 and set(np.unique(Wa)) == {0, 1}, "a vocabulary of common ingredients, as 0s and 1s")
b = nb.bernoulli_fit(Wa, wa)
skb = BernoulliNB(alpha=1.0).fit(Wa, wa)
check(np.allclose(np.log(b["theta"]), skb.feature_log_prob_), "the same smoothed shares as BernoulliNB")
check(np.allclose(nb.posterior(nb.bernoulli_log_joint(b, Wv)), skb.predict_proba(Wv)), "the same posteriors")
b0 = nb.bernoulli_fit(Wa, wa, alpha=1e-12)
check(np.isclose(b0["theta"], 0, atol=1e-9).any() or np.isclose(b0["theta"], 1, atol=1e-9).any(),
      "without smoothing, some shares are 0 or 1")

# 1.6
tw = nb.telling_words(b, 5)
check_eq(len(tw), 10, "five words at each end")
check(tw.is_monotonic_decreasing and tw.iloc[0] > 3 and tw.iloc[-1] < -1.5, "strong evidence at both ends")
check("emulsifier" in tw.index[:5], "an emulsifier is the strongest sign of ultra-processing")

# 1.7
c = nb.compare(Wa, wa, Wv, wv)
check_eq(list(c.index), ["BernoulliNB", "MultinomialNB", "BernoulliNB, calibrated", "LogisticRegression"], "four models")
check(c.loc["BernoulliNB", "AUC"] > 0.9, "naive Bayes ranks well: AUC above 0.9")
check(c.loc["BernoulliNB", "extreme"] > 0.4, "but it is very sure of itself")
check(c.loc["BernoulliNB, calibrated", "Brier"] < c.loc["BernoulliNB", "Brier"]
      and c.loc["BernoulliNB, calibrated", "extreme"] < c.loc["BernoulliNB", "extreme"], "calibration makes it honest")
report("test_nb")
