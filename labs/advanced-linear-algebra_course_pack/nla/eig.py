"""Eigenvalues (Unit 4). In practice: numpy.linalg.eigh and eig, scipy.sparse.linalg.eigsh and eigs."""
import numpy as np

from . import lu as _lu
from . import qr as _qr


def rayleigh(A, v):
    """The Rayleigh quotient v^T A v / v^T v: the best guess of an eigenvalue when v is near an eigenvector."""
    return (v @ (A @ v)) / (v @ v)


def power(A, v, steps):
    """Power iteration: multiply, normalise. Returns v and the list of Rayleigh quotients."""
    v = v / np.linalg.norm(v)
    history = []
    for _ in range(steps):
        w = A @ v
        history.append(v @ w)
        v = w / np.linalg.norm(w)
    return v, history


def inverse(A, mu, v, steps):
    """Inverse iteration with the shift mu: power iteration on (A - mu I)^-1, with ONE factorisation."""
    p, F = _lu.lu(A - mu * np.eye(len(A)))
    v = v / np.linalg.norm(v)
    history = []
    for _ in range(steps):
        w = _lu.solve_factored(p, F, v)
        v = w / np.linalg.norm(w)
        history.append(rayleigh(A, v))
    return v, history


def rqi(A, v, steps):
    """Rayleigh quotient iteration: inverse iteration whose shift is the latest Rayleigh quotient."""
    v = v / np.linalg.norm(v)
    history = [rayleigh(A, v)]
    for _ in range(steps):
        M = A - history[-1] * np.eye(len(A))
        try:
            w = np.linalg.solve(M, v)
        except np.linalg.LinAlgError:            # the shift is an eigenvalue to the last bit: finished
            break
        v = w / np.linalg.norm(w)
        history.append(rayleigh(A, v))
    return v, history


def orthogonal(A, Q, steps):
    """Orthogonal iteration: multiply several columns by A, then make them orthonormal again with QR."""
    Q, _ = np.linalg.qr(Q)
    for _ in range(steps):
        Q, R = np.linalg.qr(A @ Q)
        flip = np.where(np.diag(R) < 0, -1.0, 1.0)     # keep the diagonal of R positive, so the signs settle
        Q = Q * flip
    return Q, Q.T @ A @ Q


def qr_steps(A, steps):
    """The plain QR algorithm: A = Q R, then A <- R Q. Returns the list of matrices."""
    T = np.array(A, dtype=float)
    out = [T]
    for _ in range(steps):
        Q, R = np.linalg.qr(T)
        flip = np.where(np.diag(R) < 0, -1.0, 1.0)
        T = (flip[:, None] * R) @ (Q * flip)
        out.append(T)
    return out


def tridiagonalise(A):
    """Q^T A Q = T, tridiagonal, for a symmetric A, by n - 2 Householder reflections applied from both sides."""
    T = np.array(A, dtype=float)
    n = len(T)
    Q = np.eye(n)
    for k in range(n - 2):
        v, _ = _qr.house(T[k + 1:, k])
        T[k + 1:, :] -= 2 * np.outer(v, v @ T[k + 1:, :])
        T[:, k + 1:] -= 2 * np.outer(T[:, k + 1:] @ v, v)
        Q[:, k + 1:] -= 2 * np.outer(Q[:, k + 1:] @ v, v)
    return Q, T


def wilkinson_shift(a, b, c):
    """The eigenvalue of [[a, b], [b, c]] that is nearer to c."""
    if b == 0:
        return c
    d = (a - c) / 2
    sign = 1.0 if d >= 0 else -1.0
    return c - sign * b * b / (abs(d) + np.hypot(d, b))


def symmetric_eig(A, tol=1e-15):
    """The eigenvalues of a symmetric matrix: tridiagonalise, then shifted QR steps with deflation.

    Returns the eigenvalues in increasing order and the number of QR steps used."""
    _, T = tridiagonalise(A)
    n, steps, found = len(T), 0, []
    while n > 1:
        if abs(T[n - 1, n - 2]) <= tol * (abs(T[n - 1, n - 1]) + abs(T[n - 2, n - 2])):
            found.append(T[n - 1, n - 1])                   # the last row has split off: one eigenvalue is found
            n -= 1
            T = T[:n, :n]
            continue
        mu = wilkinson_shift(T[n - 2, n - 2], T[n - 1, n - 2], T[n - 1, n - 1])
        Q, R = np.linalg.qr(T - mu * np.eye(n))
        T = R @ Q + mu * np.eye(n)
        T = (T + T.T) / 2
        steps += 1
    found.append(T[0, 0])
    return np.sort(np.array(found)), steps
