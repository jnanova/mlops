"""contrastive.py (Lab 6): a sentence encoder trained by contrast, and an index that searches a part of the
collection: k-means and the inverted file (IVF) of vector search.

    info_nce(q, d, tau)               the loss: each query must pick its own document among the batch's
    train_encoder(model, tok, pairs)  steps of AdamW on batches of (query, document) pairs
    kmeans(X, k, iters, seed)         k centres of unit vectors, by Lloyd's algorithm on the cosine
    IVF(D, centres)                   the documents filed under their nearest centre
    ivf_search(ivf, Q, k, nprobe)     search only the nprobe lists nearest to each query
    overlap_at_k(approx, exact, k)    the share of the exact top k that the approximate search also returns
"""
import os
import sys

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import search_given as search  # noqa: E402  (mean_pool and encode of Lab 5, given)


def info_nce(q, d, tau=0.05):
    """q, d: (B, H) unit vectors; row i of d is the document of query i, and the other rows are its negatives.
    The mean over the batch of the cross-entropy of the scores q d^T / tau with the right document as the class:
    F.cross_entropy(q @ d.T / tau, [0, 1, ..., B-1])."""
    # TODO 6.1: InfoNCE
    raise NotImplementedError("TODO 6.1")


def embed(model, tok, texts, max_length, device="cpu"):
    """Unit vectors of texts, with gradients: tokenise, run the model, search.mean_pool, normalise."""
    e = tok(texts, padding=True, truncation=True, max_length=max_length, return_tensors="pt").to(device)
    return F.normalize(search.mean_pool(model(**e).last_hidden_state, e["attention_mask"]), dim=-1)


def train_encoder(model, tok, pairs, steps=200, batch=32, tau=0.05, lr=1e-4, seed=0, device="cpu", log=print):
    """pairs: a list of (query, document) texts. For each step: draw batch pairs without replacement
    (torch.randperm with a generator seeded with seed, a new permutation each step); embed the queries
    (max_length 32) and the documents (max_length 256); loss = info_nce; AdamW (lr, weight decay 0.01) step with
    the gradient norm clipped to 1. Returns the list of the losses. The model is left in evaluation mode."""
    # TODO 6.2: Training by contrast
    raise NotImplementedError("TODO 6.2")


def kmeans(X, k, iters=20, seed=0):
    """X: (n, H) unit vectors. Start from k rows of X chosen without replacement (np.random.default_rng(seed)
    .choice). Then iters times: give each row the centre with the largest dot product (ties: the lower number);
    move each centre to the mean of its rows, scaled to length 1 (a centre with no rows stays where it is).
    Returns (centres (k, H), the centre number of each row)."""
    # TODO 6.3: k-means
    raise NotImplementedError("TODO 6.3")


class IVF:
    """The inverted file: centres (k, H), and lists[j], the NumPy array of the numbers of the documents whose
    nearest centre is j, in increasing order. D is kept to score the candidates."""

    def __init__(self, D, centres):
        # TODO 6.4: Filing the documents
        raise NotImplementedError("TODO 6.4")


def ivf_search(ivf, Q, k=10, nprobe=4):
    """For each query: the nprobe centres with the largest dot product; the documents of their lists are the
    candidates; return their k best by dot product, best first (np.argsort of minus the scores, kind="stable"),
    as a list of lists (shorter than k if there are fewer candidates)."""
    # TODO 6.5: Searching a few lists
    raise NotImplementedError("TODO 6.5")


def overlap_at_k(approx, exact, k=10):
    """The mean over queries of |approx[i][:k] and exact[i][:k] in common| / k."""
    # TODO 6.6: How much is lost
    raise NotImplementedError("TODO 6.6")
