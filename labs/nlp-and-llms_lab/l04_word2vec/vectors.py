"""vectors.py (Lab 4): word vectors two ways: counts of neighbours turned into PPMI and cut down by the SVD, and
word2vec's skip-gram with negative sampling trained in PyTorch.

    cooccurrence(ids, V, window)     a sparse V x V matrix: how often word j is within window words of word i
    ppmi(C, alpha)                   positive pointwise mutual information, with the context counts raised to alpha
    svd_embed(M, k)                  k-dimensional word vectors U_k sqrt(S_k) from the truncated SVD of M
    nearest(E, vocab, word, k)       the k words whose vectors have the largest cosine with word's
    analogy(E, vocab, a, b, c)       the word d for "a is to b as c is to d": the nearest to b - a + c
    keep_prob(counts, t)             the chance that subsampling keeps each word: min(1, sqrt(t / f))
    noise_dist(counts, power)        the distribution of the negative samples: counts to the power 0.75, normalised
    skipgram_pairs(ids, window)      every (centre, context) pair within window words, as two arrays
    SGNS(V, d)                       the model: an input and an output vector for each word, and its loss
    train_sgns(...)                  training: subsample, make pairs, draw negatives, take steps of Adam
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import torch
from torch import nn
import torch.nn.functional as F


def cooccurrence(ids, V, window=4):
    """ids: a NumPy array of word numbers 0..V-1 (a text). Entry (i, j) of the result counts the positions where
    word i has word j at a distance of 1 to window words, before or after it. The matrix is symmetric, float64,
    scipy.sparse CSR."""
    # TODO 4.1: Counting neighbours
    raise NotImplementedError("TODO 4.1")


def ppmi(C, alpha=0.75):
    """C: counts (sparse). PMI(i, j) = log( P(i, j) / (P(i) P_alpha(j)) ), where P(i, j) = C_ij / N, N the sum of
    all of C; P(i) = row sum i / N; and P_alpha(j) = c_j^alpha / sum_k c_k^alpha, c_j the column sum. Keep the
    positive values only (the others, and the zeros of C, are 0). Return a CSR matrix."""
    # TODO 4.2: PPMI
    raise NotImplementedError("TODO 4.2")


def svd_embed(M, k=100):
    """The k largest singular values S_k of M and their left singular vectors U_k
    (scipy.sparse.linalg.svds(M, k)): return U_k * sqrt(S_k), one row per word, the columns in order of
    decreasing singular value."""
    # TODO 4.3: The truncated SVD
    raise NotImplementedError("TODO 4.3")


def nearest(E, vocab, word, k=8):
    """vocab: the list of words (word i has row i of E). The k other words with the largest cosine similarity to
    word, largest first, as [(word, cosine)]."""
    # TODO 4.4: Nearest neighbours
    raise NotImplementedError("TODO 4.4")


def analogy(E, vocab, a, b, c):
    """"a is to b as c is to ?": with every row of E scaled to length 1, the word, other than a, b and c, whose
    vector has the largest cosine with u_b - u_a + u_c."""
    # TODO 4.5: Analogies
    raise NotImplementedError("TODO 4.5")


def keep_prob(counts, t=1e-4):
    """counts: a NumPy array of word counts. With f the share of the text that each word makes up, the chance of
    keeping an occurrence of the word: min(1, sqrt(t / f)) (Mikolov and others, 2013). Frequent words are thinned;
    rare words are always kept."""
    # TODO 4.6: Subsampling
    raise NotImplementedError("TODO 4.6")


def noise_dist(counts, power=0.75):
    """The distribution of the negative samples: counts ** power, divided by its sum."""
    # TODO 4.7: The noise distribution
    raise NotImplementedError("TODO 4.7")


def skipgram_pairs(ids, window=4):
    """(centre, context): two NumPy arrays with one entry for each pair of positions at a distance of 1 to
    window, in both directions: first all the pairs at distance 1 (forward, then backward), then distance 2..."""
    # TODO 4.8: Skip-gram pairs
    raise NotImplementedError("TODO 4.8")


class SGNS(nn.Module):
    """Two tables of V vectors of d numbers: inp (the word as a centre) and out (the word as a context). inp starts
    uniform in [-0.5/d, 0.5/d], out at zero (as in word2vec)."""

    def __init__(self, V, d):
        super().__init__()
        self.inp = nn.Embedding(V, d)
        self.out = nn.Embedding(V, d)
        nn.init.uniform_(self.inp.weight, -0.5 / d, 0.5 / d)
        nn.init.zeros_(self.out.weight)

    def forward(self, centre, context, negatives):
        """centre, context: (B,) word numbers; negatives: (B, K). The mean over the batch of
        -log sigmoid(v_c . u_o) - sum_k log sigmoid(-v_c . u_k), v from inp and u from out."""
        # TODO 4.9: The loss of skip-gram with negative sampling
        raise NotImplementedError("TODO 4.9")


def train_sgns(ids, counts, d=100, window=4, k=5, epochs=3, batch=4096, lr=0.003, t=1e-4, seed=0, log=print):
    """Train SGNS on the text ids. Each epoch: keep each position with keep_prob(counts, t) of its word (a NumPy
    generator seeded with seed + epoch); make skipgram_pairs of what is left; shuffle them; for each batch draw
    k negatives per pair from noise_dist(counts) (torch.multinomial with a generator seeded with seed), and take
    a step of torch.optim.Adam. Returns (the inp vectors as a NumPy array, the list of mean losses of the
    epochs)."""
    # TODO 4.10: Training
    raise NotImplementedError("TODO 4.10")
