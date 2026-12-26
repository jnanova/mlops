"""Triangular systems and LU factorisation (Unit 2). In practice: scipy.linalg.solve, lu_factor and lu_solve."""
import numpy as np


def forward(L, b, unit=False):
    """Solve L y = b for a lower triangular L, from the first equation down. unit=True: ones on the diagonal."""
    y = np.array(b, dtype=float)
    for i in range(len(y)):
        y[i] = y[i] - L[i, :i] @ y[:i]
        if not unit:
            y[i] = y[i] / L[i, i]
    return y


def back(U, b):
    """Solve U x = b for an upper triangular U, from the last equation up."""
    x = np.array(b, dtype=float)
    for i in reversed(range(len(x))):
        x[i] = (x[i] - U[i, i + 1:] @ x[i + 1:]) / U[i, i]
    return x


def split(F):
    """The factors L (unit lower) and U (upper) stored together in one array F."""
    return np.tril(F, -1) + np.eye(len(F)), np.triu(F)


def lu_plain(A):
    """A = L U without row exchanges, both factors in one array. Only for teaching: it can fail (Lecture 11)."""
    F = np.array(A, dtype=float)
    n = len(F)
    for k in range(n - 1):
        F[k + 1:, k] /= F[k, k]                                       # the multipliers
        F[k + 1:, k + 1:] -= np.outer(F[k + 1:, k], F[k, k + 1:])     # subtract multiples of row k
    return F


def lu(A):
    """P A = L U with partial pivoting: returns (p, F), where A[p] = L U and F holds both factors."""
    F = np.array(A, dtype=float)
    n = len(F)
    p = np.arange(n)
    for k in range(n - 1):
        r = k + int(np.argmax(np.abs(F[k:, k])))                      # the largest entry of column k, from row k down
        if r != k:
            F[[k, r]] = F[[r, k]]
            p[[k, r]] = p[[r, k]]
        if F[k, k] != 0:
            F[k + 1:, k] /= F[k, k]
            F[k + 1:, k + 1:] -= np.outer(F[k + 1:, k], F[k, k + 1:])
    return p, F


def lu_block(A, b=32):
    """P A = L U in blocks of b columns: the same factors, but most of the work is one matrix product per block."""
    F = np.array(A, dtype=float)
    n = len(F)
    p = np.arange(n)
    for k in range(0, n, b):
        e = min(k + b, n)
        for j in range(k, e):                                         # factor the panel of columns k..e-1
            r = j + int(np.argmax(np.abs(F[j:, j])))
            if r != j:
                F[[j, r]] = F[[r, j]]
                p[[j, r]] = p[[r, j]]
            if F[j, j] != 0:
                F[j + 1:, j] /= F[j, j]
                F[j + 1:, j + 1:e] -= np.outer(F[j + 1:, j], F[j, j + 1:e])
        if e < n:
            for j in range(k, e):                                     # the block row of U: solve with the panel's L
                F[j + 1:e, e:] -= np.outer(F[j + 1:e, j], F[j, e:])
            F[e:, e:] -= F[e:, k:e] @ F[k:e, e:]                      # the big update: a matrix product
    return p, F


def solve(A, b):
    """Solve A x = b: factor with partial pivoting, then two triangular solves."""
    p, F = lu(A)
    return solve_factored(p, F, b)


def solve_factored(p, F, b):
    return back(F, forward(F, np.asarray(b, dtype=float)[p], unit=True))


def solve_factored_t(p, F, b):
    """Solve A^T x = b with the same factors: U^T w = b, L^T z = w, then undo the exchanges."""
    w = forward(F.T, b)
    z = np.array(w)
    for i in reversed(range(len(z))):
        z[i] = z[i] - F[i + 1:, i] @ z[i + 1:]
    x = np.empty_like(z)
    x[p] = z
    return x


def growth(A):
    """The growth factor of LU with partial pivoting: the largest entry of U over the largest entry of A."""
    _, F = lu(A)
    return np.abs(np.triu(F)).max() / np.abs(A).max()


def refine(A, b, steps=3, low=np.float32):
    """Solve in low precision, then improve: r = b - A x in double, solve A d = r with the cheap factors, x = x + d.
    Returns the list of iterates."""
    import scipy.linalg as sl
    A, b = np.asarray(A, dtype=float), np.asarray(b, dtype=float)
    factors = sl.lu_factor(A.astype(low))
    x = sl.lu_solve(factors, b.astype(low)).astype(float)
    xs = [x]
    for _ in range(steps):
        r = b - A @ x
        size = np.abs(r).max()
        if size == 0:
            break
        x = x + size * sl.lu_solve(factors, (r / size).astype(low))
        xs.append(x)
    return xs


def smw_solve(solve_A, U, V, b):
    """Solve (A + U V^T) x = b when A x = b can be solved cheaply: the Sherman-Morrison-Woodbury formula."""
    U, V = U.reshape(len(b), -1), V.reshape(len(b), -1)
    y = solve_A(b)
    Z = np.column_stack([solve_A(U[:, j]) for j in range(U.shape[1])])
    small = np.eye(U.shape[1]) + V.T @ Z
    return y - Z @ np.linalg.solve(small, V.T @ y)
