"""Cholesky factorisation (Lecture 13). In practice: numpy.linalg.cholesky, scipy.linalg.cho_factor and cho_solve."""
import numpy as np

from .lu import back, forward


class NotPositiveDefinite(ValueError):
    pass


def cholesky(A):
    """A = L L^T for a symmetric positive definite A: L is lower triangular with a positive diagonal."""
    A = np.asarray(A, dtype=float)
    n = len(A)
    L = np.zeros((n, n))
    for j in range(n):
        d = A[j, j] - L[j, :j] @ L[j, :j]
        if d <= 0:
            raise NotPositiveDefinite(f"step {j + 1}: the number under the square root is {d:.4g}")
        L[j, j] = np.sqrt(d)
        L[j + 1:, j] = (A[j + 1:, j] - L[j + 1:, :j] @ L[j, :j]) / L[j, j]
    return L


def solve(A, b):
    """Solve A x = b for a symmetric positive definite A: L y = b, then L^T x = y."""
    L = cholesky(A)
    return back(L.T, forward(L, b))
