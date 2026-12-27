"""nla: the course library of Advanced Linear Algebra (numerical linear algebra).

Short, readable versions of the algorithms of the course, written with NumPy only. Each function says in its
docstring which library routine does the same work in practice: use that routine in real programs.

    from nla import show, lu, qr, eig, iterative
"""
import numpy as np

__all__ = ["show", "digits_right", "fp", "norms", "cache", "lu", "chol", "banded", "sparse", "qr", "lsq", "eig",
           "svd", "iterative", "krylov", "multigrid", "data"]


def show(A, decimals=4, title=None):
    """Print a vector or a matrix with a fixed number of decimals, the columns lined up (and no minus sign on 0)."""
    M = np.atleast_2d(np.asarray(A, dtype=float))
    M = np.round(M, decimals) + 0.0
    text = [[f"{x:.{decimals}f}" for x in row] for row in M]
    width = max(len(s) for row in text for s in row)
    if title:
        print(title)
    for row in text:
        print("  ".join(s.rjust(width) for s in row))


def digits_right(x, exact):
    """How many decimal digits of x are right: -log10 of the relative error, rounded down, between 0 and 16."""
    x, exact = np.asarray(x, dtype=float), np.asarray(exact, dtype=float)
    err = np.linalg.norm(x - exact) / np.linalg.norm(exact)
    if not np.isfinite(err) or err >= 1:
        return 0
    return 16 if err < 1e-16 else int(-np.log10(err))
