"""A small neural network for names, in NumPy: average the vectors of the character
n-grams of a name, then a linear layer (the model of fastText; Joulin et al., 2017).

Unlike the linear classifiers of names.py, its result depends on random numbers in three
places, and each has its own seed: the start values of the weights, the order of the
training names, and (outside this file) the split of the data.
"""
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer


class Net:
    def __init__(self, dim=32, epochs=12, rate=1.0, batch=16,
                 init_seed=0, order_seed=0):
        self.dim, self.epochs, self.rate, self.batch = dim, epochs, rate, batch
        self.init_seed, self.order_seed = init_seed, order_seed

    def fit(self, names, groups):
        self.features = CountVectorizer(analyzer="char_wb", ngram_range=(3, 5),
                                        binary=True, min_df=2)
        X = self._mean(self.features.fit_transform(names))
        self.classes, y = np.unique(np.asarray(groups, str), return_inverse=True)
        k, rng = len(self.classes), np.random.default_rng(self.init_seed)
        self.E = rng.normal(0, 0.1, (X.shape[1], self.dim))
        self.W = rng.normal(0, 0.1, (self.dim, k))
        order, steps = np.random.default_rng(self.order_seed), 0
        total = self.epochs * -(-len(y) // self.batch)
        for _ in range(self.epochs):
            shuffled = order.permutation(len(y))
            for i in range(0, len(y), self.batch):
                b = shuffled[i:i + self.batch]
                rate = self.rate * (1 - steps / total)
                steps += 1
                H = X[b] @ self.E                          # one row for each name
                G = self._softmax(H @ self.W)
                G[np.arange(len(b)), y[b]] -= 1            # gradient at the output
                G /= len(b)
                dE = X[b].T.tocsr()
                used = np.unique(dE.nonzero()[0])
                # each n-gram is one of many in its name: its step is made larger
                self.E[used] -= 20 * rate * (dE[used] @ (G @ self.W.T))
                self.W -= rate * (H.T @ G)
        return self

    def predict(self, names):
        H = self._mean(self.features.transform(names)) @ self.E
        return self.classes[np.argmax(H @ self.W, axis=1)]

    @staticmethod
    def _mean(X):
        X = X.astype(float).tocsr()
        X.data /= np.repeat(np.maximum(np.diff(X.indptr), 1), np.diff(X.indptr))
        return X

    @staticmethod
    def _softmax(Z):
        P = np.exp(Z - Z.max(axis=1, keepdims=True))
        return P / P.sum(axis=1, keepdims=True)
