"""The SVD: one-sided Jacobi, low-rank approximation and the randomised SVD (Unit 4). In practice: numpy.linalg.svd,
scipy.sparse.linalg.svds, sklearn.utils.extmath.randomized_svd."""
import numpy as np


def rotate_pair(x, y):
    """c and s of the rotation that makes the two columns c*x - s*y and s*x + c*y orthogonal."""
    a, b, g = x @ x, y @ y, x @ y
    if g == 0:
        return 1.0, 0.0
    z = (b - a) / (2 * g)
    t = (1.0 if z >= 0 else -1.0) / (abs(z) + np.hypot(1.0, z))     # the smaller of the two possible angles
    c = 1 / np.hypot(1.0, t)
    return c, c * t


def jacobi(A, tol=1e-15, max_sweeps=30):
    """A = U diag(s) V^T: rotate pairs of columns until all are orthogonal. The lengths are then the singular values.

    Returns U, s, V^T and the number of sweeps. A must have at least as many rows as columns and full rank."""
    W = np.array(A, dtype=float)
    n = W.shape[1]
    V = np.eye(n)
    sweeps = 0
    for sweeps in range(1, max_sweeps + 1):
        worst = 0.0
        for i in range(n - 1):
            for j in range(i + 1, n):
                x, y = W[:, i], W[:, j]
                cosine = abs(x @ y) / (np.linalg.norm(x) * np.linalg.norm(y))
                worst = max(worst, cosine)
                if cosine > tol:
                    c, s = rotate_pair(x, y)
                    for M in (W, V):
                        M[:, i], M[:, j] = c * M[:, i] - s * M[:, j], s * M[:, i] + c * M[:, j]
        if worst <= tol:
            break
    s = np.linalg.norm(W, axis=0)
    order = np.argsort(-s)
    return W[:, order] / s[order], s[order], V[:, order].T, sweeps


def best_rank(A, k):
    """The best approximation of rank k, from the full SVD."""
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    return (U[:, :k] * s[:k]) @ Vt[:k]


def randomized(A, k, extra=10, passes=1, rng=None):
    """An approximate SVD of rank k from a random sketch: Y = A Omega, an orthonormal basis Q of Y, and the small SVD
    of Q^T A. `passes` extra multiplications by A A^T sharpen the sketch. A may be a matrix or a LinearOperator."""
    rng = np.random.default_rng(0) if rng is None else rng
    n = A.shape[1]
    Q, _ = np.linalg.qr(A @ rng.standard_normal((n, k + extra)))
    for _ in range(passes):
        Z, _ = np.linalg.qr(A.T @ Q)
        Q, _ = np.linalg.qr(A @ Z)
    B = (A.T @ Q).T
    U, s, Vt = np.linalg.svd(B, full_matrices=False)
    return Q @ U[:, :k], s[:k], Vt[:k]
