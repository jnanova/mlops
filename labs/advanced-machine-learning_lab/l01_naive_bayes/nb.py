"""nb.py (Lab 1): naive Bayes. Is a product ultra-processed (NOVA group 4)? First from the seven nutrients, then from
the words of its list of ingredients.

A naive Bayes classifier models how the features of each class are spread, p(x | class), assumes that the features
are independent within a class, and turns the model round with Bayes' theorem. It is fitted by counting and
averaging, in one pass over the data, and it is the first generative model of the course.

    frames_nutrients(p)            (X_fit, y_fit, X_val, y_val): the seven nutrients, NOVA 4 or not (given)
    frames_words(p, ing)           the same products' ingredients as 0/1 columns, one for each common ingredient (given)
    gaussian_fit(X, y)             class priors, means and variances: Gaussian naive Bayes, fitted by hand
    gaussian_log_joint(fit, X)     log p(class) + sum of log N(x_j; mean, variance): one column for each class
    posterior(log_joint)           the probabilities of the classes, computed safely in log space
    bernoulli_fit(X, y, alpha)     class priors and the smoothed share of each word in each class
    bernoulli_log_joint(fit, X)    log p(class) + log-probability of the words present and of those absent
    telling_words(fit, k)          the k ingredients that most point to NOVA 4, and the k that most point away
    compare(Xa, ya, Xv, yv)        AUC, Brier score and share of extreme probabilities of four classifiers
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.special import logsumexp
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import BernoulliNB, MultinomialNB

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402


def frames_nutrients(p):
    """Given: the training products with a NOVA group and all seven nutrients; y = 1 for NOVA 4. Split 75 : 25,
    stratified (random_state 0), into a part to fit and a part to validate."""
    d = labdata.complete(labdata.split(p)[0], labdata.NUTRIENTS)
    d = d[d["nova_group"].notna()]
    y = (d["nova_group"] == 4).astype(int).to_numpy()
    Xa, Xv, ya, yv = train_test_split(d[labdata.NUTRIENTS], y, test_size=0.25, random_state=0, stratify=y)
    return Xa, ya, Xv, yv


def frames_words(p, ing, min_products=20):
    """Given: the training products with a NOVA group and a list of ingredients (Release 2), split as above. Each
    product becomes a row of 0s and 1s, one column for each ingredient named by at least min_products of the
    products to fit (the vocabulary is chosen from them alone), 1 if the product's list names it."""
    tr = labdata.split(p)[0]
    d = tr[tr["nova_group"].notna() & tr["code"].isin(set(ing["code"]))]
    y = (d["nova_group"] == 4).astype(int).to_numpy()
    ca, cv, ya, yv = train_test_split(d["code"].to_numpy(), y, test_size=0.25, random_state=0, stratify=y)
    counts = ing[ing["code"].isin(set(ca))].groupby("ingredient")["code"].nunique()
    vocab = sorted(counts[counts >= min_products].index)

    def rows(codes):
        m = ing[ing["code"].isin(set(codes)) & ing["ingredient"].isin(vocab)]
        t = pd.crosstab(m["code"], m["ingredient"]).reindex(index=codes, columns=vocab, fill_value=0)
        return (t > 0).astype(int)

    return rows(ca), ya, rows(cv), yv


def gaussian_fit(X, y):
    """A dict: "classes" (sorted), "prior" (share of each class), "mean" and "var" (arrays classes x features: the
    mean and the variance, with ddof 0, of each feature within each class). Like scikit-learn, add to every
    variance 1e-9 times the largest variance of any feature over all the data, so that none is zero."""
    # TODO 1.1: Gaussian naive Bayes, fitted by counting and averaging
    raise NotImplementedError("TODO 1.1")


def gaussian_log_joint(fit, X):
    """An array n x classes: log prior + sum over features of the log of the normal density
    N(x_j; mean, var) = exp(-(x_j - mean)^2 / (2 var)) / sqrt(2 pi var)."""
    # TODO 1.2: The log of prior times likelihood, for every class
    raise NotImplementedError("TODO 1.2")


def posterior(log_joint):
    """p(class | x) from the log joint: subtract the log of the sum over classes, computed with logsumexp (so that
    nothing overflows or underflows), then exponentiate. Each row sums to 1."""
    # TODO 1.3: From the joint to the posterior, in log space
    raise NotImplementedError("TODO 1.3")


def bernoulli_fit(X, y, alpha=1.0):
    """A dict: "classes", "prior", "theta" (classes x words: (number of products of the class that name the word +
    alpha) / (number of products of the class + 2 alpha), the Laplace-smoothed share) and "words" (the columns)."""
    # TODO 1.4: Bernoulli naive Bayes: the smoothed share of each word in each class
    raise NotImplementedError("TODO 1.4")


def bernoulli_log_joint(fit, X):
    """An array n x classes: log prior + sum over words of x log theta + (1 - x) log(1 - theta). A word that is
    absent counts as evidence too."""
    # TODO 1.5: The words present, and the words absent
    raise NotImplementedError("TODO 1.5")


def telling_words(fit, k=10):
    """A Series, index the words, of log(theta[NOVA 4] / theta[not]) (the log of how many times more often the word
    appears in NOVA 4 lists): the k largest followed by the k smallest, sorted from largest to smallest."""
    # TODO 1.6: Which ingredients tell: the log of the ratio of the shares
    raise NotImplementedError("TODO 1.6")


def compare(Xa, ya, Xv, yv):
    """A DataFrame, index "BernoulliNB", "MultinomialNB", "BernoulliNB, calibrated", "LogisticRegression", columns
    "AUC", "Brier" and "extreme" (the share of validation products given a probability below 0.01 or above 0.99),
    for BernoulliNB(), MultinomialNB(), CalibratedClassifierCV(BernoulliNB(), method="isotonic", cv=5) and
    LogisticRegression(max_iter=2000), each fitted to Xa, ya and scored with predict_proba on Xv, yv."""
    # TODO 1.7: Naive Bayes against logistic regression: ranking and honesty
    raise NotImplementedError("TODO 1.7")
