"""Iterative methods for A x = b (Unit 5). In practice: scipy.sparse.linalg.cg, gmres, lsqr and LinearOperator."""
import numpy as np


def jacobi(A, b, x, steps):
    """Jacobi: solve equation i for x_i, always with the values of the PREVIOUS sweep. Returns all iterates."""
    d = A.diagonal()
    xs = [np.array(x, dtype=float)]
    for _ in range(steps):
        xs.append(xs[-1] + (b - A @ xs[-1]) / d)
    return xs


def sor(A, b, x, steps, omega=1.0):
    """Gauss-Seidel (omega = 1): like Jacobi, but each new value is used at once. omega > 1: over-relaxation."""
    A = A.toarray() if hasattr(A, "toarray") else np.asarray(A, dtype=float)
    xs = [np.array(x, dtype=float)]
    for _ in range(steps):
        x = xs[-1].copy()
        for i in range(len(b)):
            gs = (b[i] - A[i, :i] @ x[:i] - A[i, i + 1:] @ x[i + 1:]) / A[i, i]
            x[i] += omega * (gs - x[i])
        xs.append(x)
    return xs


def gauss_seidel(A, b, x, steps):
    return sor(A, b, x, steps, 1.0)


def steepest(A, b, x, steps):
    """Steepest descent for a symmetric positive definite A: walk along the residual, to the lowest point."""
    xs = [np.array(x, dtype=float)]
    for _ in range(steps):
        r = b - A @ xs[-1]
        if r @ r == 0:
            break
        xs.append(xs[-1] + (r @ r) / (r @ (A @ r)) * r)
    return xs


def cg(A, b, x=None, tol=1e-10, maxiter=None, precond=None, record=None):
    """Conjugate gradients for a symmetric positive definite A, with an optional preconditioner z = precond(r).

    Stops when ||r|| <= tol ||b||. Returns x and the list of residual norms. record: a list that receives the iterates."""
    x = np.zeros(len(b)) if x is None else np.array(x, dtype=float)
    r = b - A @ x
    z = r if precond is None else precond(r)
    p = z.copy()
    rz = r @ z
    norms = [np.linalg.norm(r)]
    if record is not None:
        record.append(x.copy())
    for _ in range(maxiter or 10 * len(b)):
        if norms[-1] <= tol * np.linalg.norm(b):
            break
        Ap = A @ p                               # the only product with A in the step
        alpha = rz / (p @ Ap)                    # how far to walk
        x = x + alpha * p
        r = r - alpha * Ap
        z = r if precond is None else precond(r)
        rz, old = r @ z, rz
        p = z + (rz / old) * p                   # the next direction: the residual, corrected
        norms.append(np.linalg.norm(r))
        if record is not None:
            record.append(x.copy())
    return x, norms


def incomplete_cholesky(A):
    """L with A close to L L^T and L nonzero only where the sparse matrix A is nonzero: no fill-in is kept."""
    import scipy.sparse as sp
    A = sp.csr_array(A)
    n = A.shape[0]
    rows = [{} for _ in range(n)]
    for i in range(n):
        a = {int(j): float(v) for j, v in zip(A.indices[A.indptr[i]:A.indptr[i + 1]], A.data[A.indptr[i]:A.indptr[i + 1]])}
        for j in sorted(k for k in a if k < i):
            s = sum(v * rows[j].get(k, 0.0) for k, v in rows[i].items() if k < j)
            rows[i][j] = (a[j] - s) / rows[j][j]
        rows[i][i] = np.sqrt(a[i] - sum(v * v for v in rows[i].values()))
    ij = [(i, j) for i in range(n) for j in sorted(rows[i])]
    vals = [rows[i][j] for i, j in ij]
    return sp.csr_array((vals, ([i for i, _ in ij], [j for _, j in ij])), shape=(n, n))
