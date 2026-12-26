"""Banded matrices, the warm rod, plate and block (Lectures 14 to 16 and Unit 5). In practice: scipy.linalg.solve_banded."""
import numpy as np


def rod(n):
    """The matrix K of the warm rod: 2 on the diagonal, -1 beside it (n unknown temperatures)."""
    return 2 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)


def tridiag_solve(low, diag, up, b):
    """Elimination for a tridiagonal matrix (the Thomas algorithm): 8n flops instead of 2n^3/3.

    low[i] multiplies x[i-1] in equation i (low[0] is not used); up[i] multiplies x[i+1] (up[-1] is not used)."""
    d, x = np.array(diag, dtype=float), np.array(b, dtype=float)
    n = len(d)
    for i in range(1, n):                          # one multiplier and two updates per row
        m = low[i] / d[i - 1]
        d[i] -= m * up[i - 1]
        x[i] -= m * x[i - 1]
    x[-1] /= d[-1]
    for i in reversed(range(n - 1)):
        x[i] = (x[i] - up[i] * x[i + 1]) / d[i]
    return x


def bandwidth(A):
    """The half-bandwidth: the largest |i - j| with A[i, j] not zero."""
    i, j = np.nonzero(np.asarray(A))
    return int(np.abs(i - j).max()) if len(i) else 0


def plate(m):
    """The matrix of the warm plate on an m x m grid, numbered row by row, as a SciPy sparse array (m^2 unknowns):
    4 on the diagonal and -1 for each neighbour up, down, left and right."""
    import scipy.sparse as sp
    K = sp.diags_array([-np.ones(m - 1), 2 * np.ones(m), -np.ones(m - 1)], offsets=[-1, 0, 1])
    I = sp.eye_array(m)
    return (sp.kron(K, I) + sp.kron(I, K)).tocsr()


def block(m):
    """The matrix of a warm block on an m x m x m grid (m^3 unknowns): 6 on the diagonal and -1 for each neighbour."""
    import scipy.sparse as sp
    K = sp.diags_array([-np.ones(m - 1), 2 * np.ones(m), -np.ones(m - 1)], offsets=[-1, 0, 1])
    I = sp.eye_array(m)
    return (sp.kron(sp.kron(K, I), I) + sp.kron(sp.kron(I, K), I) + sp.kron(sp.kron(I, I), K)).tocsr()


def windy_plate(m, wind):
    """The warm plate with a wind that carries heat from left to right: no longer symmetric. wind = 0: the plate."""
    import scipy.sparse as sp
    D = sp.diags_array([-np.ones(m - 1), np.ones(m)], offsets=[-1, 0])            # value here minus value to the left
    return (plate(m) + wind * sp.kron(sp.eye_array(m), D)).tocsr()
