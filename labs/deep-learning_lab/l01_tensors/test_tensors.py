"""Tests of tensors.py (Lab 1). Run: make test (or python3 test_tensors.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import tensors as T  # noqa: E402

torch.manual_seed(0)
# 1.1
X = torch.randn(500, 4, dtype=torch.float64) * torch.tensor([1.0, 10.0, 0.1, 3.0], dtype=torch.float64) + 7
S = T.standardise(X)
check(S.shape == X.shape, "standardise keeps the shape")
check(torch.allclose(S.mean(0), torch.zeros(4, dtype=torch.float64), atol=1e-12), "every column has mean 0")
check(torch.allclose(S.std(0), torch.ones(4, dtype=torch.float64)), "every column has sd 1 (with n - 1)")

# 1.2
A, B = torch.randn(30, 5, dtype=torch.float64), torch.randn(20, 5, dtype=torch.float64)
D = T.sq_dists(A, B)
check(D.shape == (30, 20), "m x n distances")
check(torch.allclose(D, torch.cdist(A, B) ** 2, atol=1e-10), "the same as torch.cdist, squared")
check(bool((T.sq_dists(A, A).diagonal() >= 0).all()) and float(T.sq_dists(A, A).diagonal().max()) < 1e-10,
      "a point is at distance 0 from itself, never below")

# 1.3
Z = torch.randn(6, 9, dtype=torch.float64)
check(torch.allclose(T.softmax(Z, 1), torch.softmax(Z, 1)), "the same as torch.softmax along a row")
check(torch.allclose(T.softmax(Z, 0), torch.softmax(Z, 0)), "and along a column")
big = torch.tensor([[1000.0, 999.0, 0.0]], dtype=torch.float64)
check(bool(torch.isfinite(T.softmax(big)).all()) and abs(float(T.softmax(big)[0, 0]) - 0.7310585786) < 1e-9,
      "scores of 1000 do not overflow")

# 1.4, 1.5
f = lambda x: (x ** 3).sum() + torch.sin(x[0] * x[1])          # noqa: E731
x = torch.tensor([0.3, -1.2, 2.0], dtype=torch.float64)
x0 = x.clone()
gn, ga = T.numeric_grad(f, x), T.autograd_grad(f, x)
exact = 3 * x ** 2 + torch.tensor([torch.cos(x[0] * x[1]) * x[1], torch.cos(x[0] * x[1]) * x[0], 0.0],
                                  dtype=torch.float64)
check(torch.allclose(gn, exact, atol=1e-7), "central differences agree with the derivative by hand")
check(torch.allclose(ga, exact, atol=1e-12), "autograd agrees with the derivative by hand")
check(torch.equal(x, x0) and not x.requires_grad, "x is left as it was")

# 1.6 to 1.8
P = T.init(7, 16, seed=0)
X = torch.randn(64, 7, dtype=torch.float64)
y = (X[:, 0] + X[:, 1] ** 2 > 1).to(torch.float64)
p, cache = T.forward(P, X)
check(p.shape == (64,) and bool(((p > 0) & (p < 1)).all()), "64 probabilities")
check(set(cache) >= {"X", "z1", "a1", "p"}, "the cache")
gm = T.manual_backward(P, cache, y)
gA = T.autograd_backward(P, X, y)
check(all(gm[k].shape == P[k].shape for k in P), "one gradient per parameter, of its shape")
check(all(torch.allclose(gm[k], gA[k], atol=1e-12) for k in P), "the hand-written backward pass equals autograd")
check(not any(v.requires_grad for v in P.values()), "P does not start requiring grad")
w = P["W2"][:, 0]
fn = lambda v: T.bce(T.forward({**P, "W2": v.reshape(-1, 1)}, X)[0], y)   # noqa: E731
check(torch.allclose(T.numeric_grad(fn, w), gA["W2"][:, 0], atol=1e-7), "and both agree with finite differences")
report("test_tensors")
