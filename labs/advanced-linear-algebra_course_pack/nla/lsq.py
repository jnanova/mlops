"""Least squares (Unit 3). In practice: numpy.linalg.lstsq, scipy.linalg.lstsq, scipy.linalg.pinv."""
from fractions import Fraction

import numpy as np

from . import chol, qr
from .lu import back


def normal_equations(A, b):
    """Form A^T A and solve by Cholesky: fast, but it squares the condition number."""
    return chol.solve(A.T @ A, A.T @ b)


def by_qr(A, b):
    """Least squares by Householder QR: R x = the first n entries of Q^T b."""
    vs, R = qr.householder(A)
    return back(R, qr.apply_qt(vs, b)[:R.shape[1]])


def by_svd(A, b, rtol=None):
    """Least squares by the SVD, leaving out the singular values below rtol * sigma_1 (the minimum-norm solution)."""
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    rtol = max(A.shape) * np.finfo(float).eps if rtol is None else rtol
    keep = s > rtol * s[0]
    return Vt[keep].T @ ((U[:, keep].T @ b) / s[keep])


def truncated(A, b, k):
    """Least squares with only the k largest singular values."""
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    return Vt[:k].T @ ((U[:, :k].T @ b) / s[:k])


def ridge(A, b, lam):
    """min ||A x - b||^2 + lam ||x||^2, as ordinary least squares with sqrt(lam) I under A (no A^T A is formed)."""
    n = A.shape[1]
    B = np.vstack([A, np.sqrt(lam) * np.eye(n)])
    return by_qr(B, np.concatenate([b, np.zeros(n)]))


def exact(A, b):
    """The exact least-squares solution, in fractions: the normal equations solved without any rounding (slow)."""
    F = [[Fraction(float(x)) for x in row] for row in np.asarray(A, dtype=float)]
    y = [Fraction(float(x)) for x in b]
    n = len(F[0])
    M = [[sum(r[i] * r[j] for r in F) for j in range(n)] + [sum(r[i] * t for r, t in zip(F, y))] for i in range(n)]
    for k in range(n):
        p = next(i for i in range(k, n) if M[i][k] != 0)
        M[k], M[p] = M[p], M[k]
        for i in range(n):
            if i != k and M[i][k] != 0:
                f = M[i][k] / M[k][k]
                M[i] = [a - f * c for a, c in zip(M[i], M[k])]
    return np.array([float(M[k][n] / M[k][k]) for k in range(n)])
