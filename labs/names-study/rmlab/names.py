"""The names study: guess the food group of a packaged food from its name.

A method is a way to turn names into features, followed by a linear classifier. Every
experiment uses the functions of this file, so that two methods differ only in what the
experiment says they differ in.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

from . import DATA

GRID = (0.03, 0.1, 0.3, 1.0, 3.0, 10.0)      # the values of C that tuning may try
WORDS = dict(analyzer="word", token_pattern=r"\w+")
CHARS = dict(analyzer="char_wb", ngram_range=(2, 5))


def load(part="open", unique=True):
    """The products of one part ("open", "locked" or "all").

    With unique=True, one product is kept for each key (the name in lower case without
    punctuation), so that no name can be in both the training and the test set.
    """
    d = pd.read_csv(DATA / "names.csv", dtype=str)
    if part != "all":
        d = d[d.part == part]
    if unique:
        d = d.drop_duplicates("key")
    return d.reset_index(drop=True)


def make(method, C=1.0, **changes):
    """A fresh, untrained model. `changes` replaces settings of the features."""
    if method == "majority":
        return DummyClassifier(strategy="most_frequent")
    if method == "nb":
        return make_pipeline(TfidfVectorizer(**{**WORDS, "use_idf": False, "norm": None,
                                                **changes}), MultinomialNB())
    base = {"word": WORDS, "word12": {**WORDS, "ngram_range": (1, 2)},
            "char": CHARS}[method]
    return make_pipeline(TfidfVectorizer(**{**base, **changes}),
                         LinearSVC(C=C, max_iter=20_000, random_state=0))


def split(n, seed, val=0.2, test=0.2):
    """Shuffle 0..n-1 with the seed and cut it into training, validation and test."""
    order = np.random.default_rng(seed).permutation(n)
    a, b = round(n * test), round(n * (test + val))
    return order[b:], order[a:b], order[:a]


def typos(names, seed, rate=0.1):
    """Copies of the names in which each letter is damaged with probability `rate`.

    A damaged letter is dropped, doubled or replaced by a random letter, with equal
    chances. This is a simple imitation of careless typing, not real typing.
    """
    rng = np.random.default_rng(seed)
    out = []
    for name in names:
        letters = []
        for ch in name:
            if ch.isalpha() and rng.random() < rate:
                kind = rng.integers(3)
                if kind == 1:
                    letters.append(ch + ch)
                elif kind == 2:
                    letters.append(chr(97 + rng.integers(26)))
            else:
                letters.append(ch)
        out.append("".join(letters))
    return out


def accuracy(model, names, groups):
    return float(np.mean(model.predict(names) == np.asarray(groups)))


def tune(method, train, val, grid=GRID, **changes):
    """The value of the grid with the best accuracy on the validation set.

    The features do not depend on C, so they are computed once for the whole grid.
    """
    features, classifier = make(method, **changes)
    X, V = features.fit_transform(train.name), features.transform(val.name)
    scores = [float(np.mean(classifier.set_params(C=C).fit(X, train.group).predict(V)
                            == val.group)) for C in grid]
    return grid[int(np.argmax(scores))], scores


def many(function, jobs, workers=4):
    """[function(*job) for job in jobs], on several processor cores at once."""
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(function, *zip(*jobs)))


def one_run(method, data, seed, rate=0.0, grid=GRID, **changes):
    """One run of the study's protocol; returns the accuracy on the test names.

    Split by the seed; choose C on the validation names; train again on training and
    validation names together; test once. The test names get typing errors if rate > 0.
    """
    tr, va, te = split(len(data), seed)
    train, val, test = data.iloc[tr], data.iloc[va], data.iloc[te]
    if method in ("majority", "nb"):              # nothing to tune
        C = 1.0
    elif len(grid) > 1:
        C, _ = tune(method, train, val, grid, **changes)
    else:
        C = grid[0]
    model = make(method, C, **changes).fit(data.name.iloc[np.r_[tr, va]],
                                          data.group.iloc[np.r_[tr, va]])
    names = typos(test.name, seed, rate) if rate else test.name
    return accuracy(model, names, test.group)
