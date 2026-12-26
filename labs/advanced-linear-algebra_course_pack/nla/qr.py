"""QR factorisations: Gram-Schmidt, Householder and Givens (Unit 3). In practice: numpy.linalg.qr, scipy.linalg.qr."""
import numpy as np


def cgs(A):
    """Classical Gram-Schmidt: subtract from column j all its projections, computed from the ORIGINAL column."""
    A = np.asarray(A, dtype=float)
    m, n = A.shape
    Q, R = np.zeros((m, n)), np.zeros((n, n))
    for j in range(n):
        R[:j, j] = Q[:, :j].T @ A[:, j]
        v = A[:, j] - Q[:, :j] @ R[:j, j]
        R[j, j] = np.linalg.norm(v)
        Q[:, j] = v / R[j, j]
    return Q, R


def mgs(A):
    """Modified Gram-Schmidt: subtract the projections one at a time, each computed from what is LEFT of the column."""
    V = np.array(A, dtype=float)
    m, n = V.shape
    Q, R = np.zeros((m, n)), np.zeros((n, n))
    for j in range(n):
        R[j, j] = np.linalg.norm(V[:, j])
        Q[:, j] = V[:, j] / R[j, j]
        R[j, j + 1:] = Q[:, j] @ V[:, j + 1:]
        V[:, j + 1:] -= np.outer(Q[:, j], R[j, j + 1:])
    return Q, R


def loss(Q):
    """How far the columns of Q are from orthonormal: the largest entry of |Q^T Q - I|."""
    return np.abs(Q.T @ Q - np.eye(Q.shape[1])).max()


def house(x):
    """The unit vector v and the number alpha with (I - 2 v v^T) x = alpha e1. The sign avoids cancellation."""
    x = np.asarray(x, dtype=float)
    alpha = -np.linalg.norm(x) if x[0] >= 0 else np.linalg.norm(x)
    v = x.copy()
    v[0] -= alpha
    size = np.linalg.norm(v)
    if size == 0:                                  # x is the zero vector: nothing to do
        return v, 0.0
    return v / size, alpha


def householder(A):
    """A = Q R by Householder reflections. Returns the list of vectors v (which stand for Q) and the n x n matrix R."""
    R = np.array(A, dtype=float)
    m, n = R.shape
    vs = []
    for k in range(min(m - 1, n)):
        v, _ = house(R[k:, k])
        R[k:, k:] -= 2 * np.outer(v, v @ R[k:, k:])
        vs.append(v)
    return vs, np.triu(R[:n, :])


def apply_qt(vs, b):
    """Q^T b, one reflection after another: about 4mn flops, and Q is never formed."""
    y = np.array(b, dtype=float)
    for k, v in enumerate(vs):
        y[k:] -= 2 * v * (v @ y[k:])
    return y


def apply_q(vs, y):
    """Q y: the same reflections in the opposite order."""
    x = np.array(y, dtype=float)
    for k in reversed(range(len(vs))):
        x[k:] -= 2 * vs[k] * (vs[k] @ x[k:])
    return x


def givens(a, b):
    """c and s with [c s; -s c] [a; b] = [r; 0]."""
    if b == 0:
        return 1.0, 0.0
    r = np.hypot(a, b)
    return a / r, b / r


def rotate(M, i, k, c, s):
    """Replace rows i and k of M by c*row_i + s*row_k and -s*row_i + c*row_k (in place)."""
    M[[i, k]] = np.array([c * M[i] + s * M[k], -s * M[i] + c * M[k]])


def add_row(R, d, row, value):
    """Update the triangular system R x = d of a least-squares problem when one more observation arrives.

    Each entry of the new row is rotated away: about 3 n^2 flops. Returns the new R and d."""
    n = len(R)
    W = np.vstack([np.column_stack([R, d]), np.append(row, value)]).astype(float)
    for k in range(n):
        c, s = givens(W[k, k], W[n, k])
        rotate(W, k, n, c, s)
    return W[:n, :n], W[:n, n]
