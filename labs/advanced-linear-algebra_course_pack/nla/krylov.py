"""Krylov methods: Lanczos, Arnoldi and GMRES (Unit 5). In practice: scipy.sparse.linalg.eigsh, eigs and gmres."""
import numpy as np


def lanczos(A, v, k, reorthogonalise=False):
    """k steps of Lanczos for a symmetric A: returns Q (n x k, orthonormal columns) and the tridiagonal T = Q^T A Q."""
    n = len(v)
    Q = np.zeros((n, k))
    alpha, beta = np.zeros(k), np.zeros(k)
    q, before = v / np.linalg.norm(v), np.zeros(n)
    for j in range(k):
        Q[:, j] = q
        w = A @ q
        alpha[j] = q @ w
        w = w - alpha[j] * q - (beta[j - 1] * before if j else 0)      # only the last two vectors are needed
        if reorthogonalise:
            w = w - Q[:, :j + 1] @ (Q[:, :j + 1].T @ w)
        beta[j] = np.linalg.norm(w)
        if beta[j] == 0:                                               # the subspace is complete: stop early
            k = j + 1
            break
        q, before = w / beta[j], q
    T = np.diag(alpha[:k]) + np.diag(beta[:k - 1], 1) + np.diag(beta[:k - 1], -1)
    return Q[:, :k], T


def arnoldi(A, v, k):
    """k steps of Arnoldi for any square A: A Q_k = Q_{k+1} H, with H of shape (k+1) x k, zero below its subdiagonal."""
    n = len(v)
    Q, H = np.zeros((n, k + 1)), np.zeros((k + 1, k))
    Q[:, 0] = v / np.linalg.norm(v)
    for j in range(k):
        w = A @ Q[:, j]
        for i in range(j + 1):                                         # modified Gram-Schmidt against all before
            H[i, j] = Q[:, i] @ w
            w = w - H[i, j] * Q[:, i]
        H[j + 1, j] = np.linalg.norm(w)
        if H[j + 1, j] < 1e-14 * np.abs(H[:j + 1, j]).max():
            return Q[:, :j + 1], H[:j + 1, :j + 1]
        Q[:, j + 1] = w / H[j + 1, j]
    return Q, H


def gmres(A, b, k):
    """At most k steps of GMRES from x = 0: the x in the Krylov subspace with the smallest residual.
    Returns x and the residual norms."""
    beta = np.linalg.norm(b)
    Q, H = arnoldi(A, b, k)
    x, norms = np.zeros(len(b)), [beta]
    for j in range(1, H.shape[1] + 1):
        Hj = H[:j + 1, :j]
        e = np.zeros(Hj.shape[0])
        e[0] = beta
        y, *_ = np.linalg.lstsq(Hj, e, rcond=None)
        norms.append(np.linalg.norm(e - Hj @ y))
        x = Q[:, :j] @ y
    return x, norms
