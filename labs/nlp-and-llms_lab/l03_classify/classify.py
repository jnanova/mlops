"""classify.py (Lab 3): sorting products into food groups from their name and ingredients: the bag of words,
TF-IDF and naive Bayes by hand, logistic regression from scikit-learn, and how to compare two classifiers.

    features(text)                    the words of text in lower case, then its word pairs ("wheat flour")
    vocabulary(docs, min_df)          {term: column}: the terms in at least min_df documents, in sorted order
    count_matrix(docs, vocab)         a sparse matrix of counts: one row per document, one column per term
    tfidf_matrix(docs, vocab, idf)    TF-IDF rows of unit length, and the idf (learnt from docs when idf is None)
    train_nb(X, y, classes, alpha)    multinomial naive Bayes: log priors and log likelihoods with add-alpha
    predict_nb(model, X)              the most probable class of each row
    macro_f1(y_true, y_pred, classes) the mean over classes of F1, so that a small class counts as much as a big one
    confusion(y_true, y_pred, classes) counts[i][j]: products of class i predicted as class j
    top_features(weights, vocab, k)   the k terms with the largest weights
    paired_bootstrap(y, a, b, metric) how sure we can be that predictions a beat predictions b on these data
"""
import re

import numpy as np
import scipy.sparse as sp


def features(text):
    """The words of text (runs of the letters a to z after lower-casing), followed by each pair of neighbouring
    words joined by a space. "Wheat flour, salt" gives ["wheat", "flour", "salt", "wheat flour", "flour salt"]."""
    # TODO 3.1: Words and word pairs
    raise NotImplementedError("TODO 3.1")


def vocabulary(docs, min_df=2):
    """docs: a list of lists of terms. The terms that occur in at least min_df documents (a document counts once
    however often the term is in it), sorted, as {term: column number 0, 1, ...}."""
    # TODO 3.2: The vocabulary
    raise NotImplementedError("TODO 3.2")


def count_matrix(docs, vocab):
    """A scipy.sparse CSR matrix of shape (len(docs), len(vocab)) of float64: entry (i, j) is how often the term of
    column j occurs in document i. Terms that are not in vocab are left out."""
    # TODO 3.3: Counts
    raise NotImplementedError("TODO 3.3")


def tfidf_matrix(docs, vocab, idf=None):
    """(X, idf). When idf is None, learn it from docs: for the term of column j, idf[j] = ln((1 + n) / (1 + df_j))
    + 1, with n the number of documents and df_j the number that contain the term (scikit-learn's smooth idf).
    X = the counts of count_matrix times idf, column by column, and then each row divided by its Euclidean length
    (a row of zeros stays zeros). idf is a NumPy array of len(vocab)."""
    # TODO 3.4: TF-IDF
    raise NotImplementedError("TODO 3.4")


def train_nb(X, y, classes, alpha=1.0):
    """Multinomial naive Bayes. X: counts (n x V); y: the class of each row; classes: the list of classes.
    Returns (log_prior, log_lik): log_prior[k] = ln(share of rows of class k); log_lik[k, j] =
    ln((N_kj + alpha) / (N_k + alpha V)), where N_kj is the sum of column j over the rows of class k and N_k the
    sum of all the counts of class k. A class with no rows gets log_prior -inf: it is never predicted."""
    # TODO 3.5: Naive Bayes: training
    raise NotImplementedError("TODO 3.5")


def predict_nb(model, X, classes):
    """For each row x of X, the class k with the largest log_prior[k] + sum_j x_j log_lik[k, j]."""
    # TODO 3.6: Naive Bayes: predicting
    raise NotImplementedError("TODO 3.6")


def confusion(y_true, y_pred, classes):
    """A NumPy array of ints, len(classes) x len(classes): entry [i, j] counts the items of class classes[i]
    predicted as classes[j]."""
    # TODO 3.7: The confusion matrix
    raise NotImplementedError("TODO 3.7")


def macro_f1(y_true, y_pred, classes):
    """The mean over classes of F1 = 2 P R / (P + R), from the confusion matrix: precision P = TP / (TP + FP),
    recall R = TP / (TP + FN). A class with TP = 0 has F1 = 0."""
    # TODO 3.8: Macro-averaged F1
    raise NotImplementedError("TODO 3.8")


def top_features(weights, vocab, k=8):
    """The k terms of vocab whose entries in weights (a NumPy array, one per column) are largest, largest first."""
    # TODO 3.9: What the model looks at
    raise NotImplementedError("TODO 3.9")


def paired_bootstrap(y, a, b, metric, n=1000, seed=0):
    """y: the true classes; a, b: the predictions of two classifiers on the same items; metric(y, pred) a score.
    Draw n samples of len(y) item numbers with replacement (np.random.default_rng(seed).integers), and on each
    compute d = metric on a minus metric on b, on the same items. Return (the difference on all the items, the
    2.5 and 97.5 percentiles of the n values of d, and the share of the n values that are <= 0)."""
    # TODO 3.10: The paired bootstrap
    raise NotImplementedError("TODO 3.10")
