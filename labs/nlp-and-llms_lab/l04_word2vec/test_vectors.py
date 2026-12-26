"""Tests of vectors.py (Lab 4). Run: make test (or python3 test_vectors.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import scipy.sparse as sp  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import vectors as W  # noqa: E402

# 4.1
ids = np.array([0, 1, 2, 0, 1])
C = W.cooccurrence(ids, 3, window=1).toarray()
check(np.array_equal(C, [[0, 2, 1], [2, 0, 1], [1, 1, 0]]), "neighbours at distance 1")
C2 = W.cooccurrence(ids, 3, window=2).toarray()
check(np.array_equal(C2, C2.T) and C2.sum() == 2 * (4 + 3), "symmetric; 4 + 3 pairs, each counted both ways")
check(sp.issparse(W.cooccurrence(ids, 3, 1)), "sparse")

# 4.2
Cm = sp.csr_matrix(np.array([[0, 4, 1], [4, 0, 5], [1, 5, 0]], dtype=float))
P = W.ppmi(Cm, alpha=1.0).toarray()
N = 20.0
r = c = np.array([5, 9, 6]) / N
want = np.maximum(0, np.log(np.where(Cm.toarray() > 0, Cm.toarray(), np.nan) / N / np.outer(r, c)))
check(np.allclose(P, np.nan_to_num(want)), "PPMI with alpha 1 by the formula")
check(P[0, 1] > 0 and P[0, 2] == 0, "a pair seen more than chance is positive; a rarer one is cut to 0")
Pa = W.ppmi(Cm, alpha=0.75).toarray()
ca = np.array([5, 9, 6]) ** 0.75
check(abs(Pa[0, 1] - math.log(4 / N / (5 / N * ca[1] / ca.sum()))) < 1e-12, "alpha 0.75 raises the context counts")

# 4.3
rng = np.random.default_rng(0)
A = rng.normal(size=(30, 3))
M = A @ A.T
E = W.svd_embed(sp.csr_matrix(M), 3)
check_eq(E.shape, (30, 3), "30 words, 3 numbers each")
check(np.allclose(E @ E.T, M, atol=1e-8), "for M = A A^T of rank 3, E E^T gives M back")
check(np.all(np.diff(np.linalg.norm(E, axis=0)) <= 1e-9), "columns by decreasing singular value")

# 4.4, 4.5
vocab = ["man", "woman", "king", "queen", "apple"]
E = np.array([[1, 0, 0.1], [1, 1, 0.1], [3, 0, 2.9], [3, 1, 2.9], [0, 0, -1]], dtype=float)
nn_ = W.nearest(E, vocab, "king", 2)
check_eq([w for w, _ in nn_], ["queen", "man"], "the nearest to king")
check(abs(nn_[0][1] - E[3] @ E[2] / np.linalg.norm(E[3]) / np.linalg.norm(E[2])) < 1e-12, "with its cosine")
check_eq(W.analogy(E, vocab, "man", "woman", "king"), "queen", "man : woman :: king : queen")

# 4.6, 4.7
counts = np.array([1000000, 100, 1])
kp = W.keep_prob(counts, t=1e-4)
check(abs(kp[0] - math.sqrt(1e-4 / (1000000 / 1000101))) < 1e-12 and kp[1] == 1 and kp[2] == 1,
      "the frequent word is thinned, the rare kept")
nd = W.noise_dist(np.array([16, 1]), 0.75)
check(abs(nd.sum() - 1) < 1e-12 and abs(nd[0] - 8 / 9) < 1e-12, "16^0.75 = 8 against 1")

# 4.8
cen, ctx = W.skipgram_pairs(np.array([5, 6, 7]), window=2)
check_eq(list(zip(cen.tolist(), ctx.tolist())), [(5, 6), (6, 7), (6, 5), (7, 6), (5, 7), (7, 5)], "the pairs")

# 4.9
torch.manual_seed(0)
m = W.SGNS(10, 4)
check(float(m.out.weight.detach().abs().max()) == 0 and float(m.inp.weight.detach().abs().max()) <= 0.125,
      "the starting values")
with torch.no_grad():
    m.out.weight.normal_()
c, o, neg = torch.tensor([1, 2]), torch.tensor([3, 4]), torch.tensor([[5, 6], [7, 8]])
v, u = m.inp.weight, m.out.weight
want = -(F.logsigmoid((v[c] * u[o]).sum(1)) + F.logsigmoid(-(v[c].unsqueeze(1) * u[neg]).sum(2)).sum(1)).mean()
check(torch.allclose(m(c, o, neg), want), "the loss by the formula")
check(abs(W.SGNS(10, 4)(c, o, neg).item() - 3 * math.log(2)) < 1e-6, "out at zero: the loss is 3 log 2")

# 4.10: a text in which 0 and 1 always come together, and 2 and 3
text = np.array([0, 1, 4, 2, 3, 5] * 400)
Ew, losses = W.train_sgns(text, np.bincount(text), d=8, window=1, k=2, epochs=3, batch=256, lr=0.05, t=1.0,
                          log=None)
check(len(losses) == 3 and losses[-1] < losses[0], "the loss falls")
check_eq(Ew.shape, (6, 8), "6 words, 8 numbers each")
voc = ["a", "b", "c", "d", "e", "f"]
check(W.nearest(Ew, voc, "a", 1)[0][0] in ("b", "e"), "a word near a is one that shares its neighbours")

report("test_vectors")
