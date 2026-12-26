"""Multigrid for the warm plate with m x m points, m = 2^k - 1 (Unit 5, a look ahead). In practice: libraries such as
PyAMG and hypre."""
import numpy as np


def apply(u):
    """The plate matrix times u, for u stored as an m x m picture: 4 times each point minus its four neighbours."""
    v = 4 * u
    v[1:] -= u[:-1]
    v[:-1] -= u[1:]
    v[:, 1:] -= u[:, :-1]
    v[:, :-1] -= u[:, 1:]
    return v


def to_coarse(r):
    """The residual on the grid with half as many points in each direction: weighted sums of nine neighbours."""
    a = r[1::2] + 0.5 * (r[:-1:2] + r[2::2])
    return a[:, 1::2] + 0.5 * (a[:, :-1:2] + a[:, 2::2])


def to_fine(e):
    """Linear interpolation back to the fine grid."""
    k = len(e)
    a = np.zeros((2 * k + 1, k))
    a[1::2] = e
    a[:-1:2] += 0.5 * e
    a[2::2] += 0.5 * e
    u = np.zeros((2 * k + 1, 2 * k + 1))
    u[:, 1::2] = a
    u[:, :-1:2] += 0.5 * a
    u[:, 2::2] += 0.5 * a
    return u


def cycle(u, f, sweeps=2):
    """One V-cycle: smooth, correct the smooth error on the coarser grid (by the same function), smooth again."""
    if len(u) == 1:
        return f / 4
    for _ in range(sweeps):
        u = u + 0.2 * (f - apply(u))                        # damped Jacobi: 0.8 / 4 times the residual
    k = len(u) // 2
    u = u + to_fine(cycle(np.zeros((k, k)), to_coarse(f - apply(u)), sweeps))
    for _ in range(sweeps):
        u = u + 0.2 * (f - apply(u))
    return u


def solve(f, tol=1e-6, max_cycles=50):
    """Repeat V-cycles until the residual is tol times the right-hand side. Returns u and the residual norms."""
    if (len(f) + 1) & len(f):
        raise ValueError("the number of points in each direction must be 2^k - 1")
    u, norms = np.zeros_like(f), [np.linalg.norm(f)]
    while norms[-1] > tol * norms[0] and len(norms) <= max_cycles:
        u = cycle(u, f)
        norms.append(np.linalg.norm(f - apply(u)))
    return u, norms
