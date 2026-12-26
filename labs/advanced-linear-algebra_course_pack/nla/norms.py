"""Matrix norms and condition numbers (Lectures 4, 5 and 17). In practice: numpy.linalg.norm, numpy.linalg.cond."""
import numpy as np


def norm1(A):
    """The largest column sum of absolute values."""
    return max(np.abs(A).sum(axis=0))


def norminf(A):
    """The largest row sum of absolute values."""
    return max(np.abs(A).sum(axis=1))


def norm2(A):
    """The largest stretch: the largest singular value."""
    return np.linalg.svd(A, compute_uv=False)[0]


def cond2(A):
    """The 2-norm condition number: the largest singular value over the smallest."""
    s = np.linalg.svd(A, compute_uv=False)
    return s[0] / s[-1]


def inv_norm1_estimate(solve, solve_t, n, steps=5):
    """Estimate ||A^-1||_1 from a few solves with A and A^T, without forming A^-1 (Hager's method, as in LAPACK).

    solve(b) returns A^-1 b; solve_t(b) returns A^-T b. The estimate is a lower bound, usually within a factor 3."""
    x = np.full(n, 1.0 / n)
    est = 0.0
    for _ in range(steps):
        y = solve(x)
        est = max(est, np.abs(y).sum())
        z = solve_t(np.where(y >= 0, 1.0, -1.0))
        j = int(np.argmax(np.abs(z)))
        if abs(z[j]) <= z @ x:
            break
        x = np.zeros(n)
        x[j] = 1.0
    return est
