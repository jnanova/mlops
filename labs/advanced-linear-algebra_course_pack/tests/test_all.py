"""The tests of the course pack: python3 -m unittest -q (from the pack's folder)."""
import unittest

import numpy as np
import scipy.linalg as sl
import scipy.sparse.linalg as spl

from nla import banded, cache, chol, data, digits_right, eig, fp, iterative, krylov, lsq, lu, multigrid, norms, qr, sparse, svd

rng = np.random.default_rng(3)


def close(a, b, tol=1e-9):
    return np.allclose(a, b, rtol=tol, atol=tol)


class FloatingPoint(unittest.TestCase):
    def test_digits(self):
        fl = fp.Digits(3)
        self.assertEqual([fl(2 / 3), fl(1.005), fl(-0.0012345), fl(98765), fl(0)], [0.667, 1.01, -0.00123, 98800.0, 0])
        self.assertAlmostEqual(fl.u, 0.005)

    def test_toy_numbers(self):
        t = fp.toy_numbers(3, -1, 2)
        self.assertEqual((len(t), t[0], t[-1]), (16, 0.5, 7.0))

    def test_ksum(self):
        xs = [0.1] * 10
        self.assertEqual(fp.ksum(xs), 1.0)
        self.assertNotEqual(float(np.add.accumulate(xs)[-1]), 1.0)      # plain addition from left to right


class Norms(unittest.TestCase):
    def test_against_numpy(self):
        A = rng.standard_normal((5, 4))
        self.assertTrue(close(norms.norm1(A), np.linalg.norm(A, 1)))
        self.assertTrue(close(norms.norminf(A), np.linalg.norm(A, np.inf)))
        self.assertTrue(close(norms.norm2(A), np.linalg.norm(A, 2)))
        self.assertTrue(close(norms.cond2(A), np.linalg.cond(A)))

    def test_estimate(self):
        for n in (5, 20, 60):
            A = rng.standard_normal((n, n))
            p, F = lu.lu(A)
            est = norms.inv_norm1_estimate(lambda b: lu.solve_factored(p, F, b), lambda b: lu.solve_factored_t(p, F, b), n)
            true = np.linalg.norm(np.linalg.inv(A), 1)
            self.assertTrue(true / 4 <= est <= true * (1 + 1e-9))


class CacheModel(unittest.TestCase):
    def test_order_and_blocks(self):
        rows, columns, tiles = (cache.matmul_misses(48, "ikj"), cache.matmul_misses(48, "ijk"),
                                cache.matmul_misses(48, "ikj", block=8))
        self.assertTrue(tiles < rows < columns)


class Systems(unittest.TestCase):
    def test_lu(self):
        for n in (1, 2, 5, 40):
            A, b = rng.standard_normal((n, n)), rng.standard_normal(n)
            p, F = lu.lu(A)
            L, U = lu.split(F)
            self.assertTrue(close(A[p], L @ U))
            self.assertTrue(close(lu.solve(A, b), np.linalg.solve(A, b), 1e-7))
            self.assertTrue(close(lu.solve_factored_t(p, F, b), np.linalg.solve(A.T, b), 1e-7))
            pb, Fb = lu.lu_block(A, 7)
            self.assertTrue((pb == p).all() and close(Fb, F))
            self.assertTrue(np.abs(L).max() <= 1)

    def test_plain_lu(self):
        L, U = lu.split(lu.lu_plain([[2, 1, -1], [4, 1, 0], [-2, 2, 1]]))
        self.assertTrue(close(L, [[1, 0, 0], [2, 1, 0], [-1, -3, 1]]) and close(np.diag(U), [2, -1, 6]))

    def test_growth_of_the_worst_matrix(self):
        n = 12
        W = np.eye(n) - np.tril(np.ones((n, n)), -1)
        W[:, -1] = 1
        self.assertEqual(lu.growth(W), 2.0 ** (n - 1))

    def test_refine(self):
        A = data.with_singular_values(np.logspace(0, -4, 50), seed=4)
        x = rng.standard_normal(50)
        xs = lu.refine(A, A @ x, 4)
        self.assertLess(digits_right(xs[0], x), 6)
        self.assertGreaterEqual(digits_right(xs[-1], x), 11)

    def test_smw(self):
        A = rng.standard_normal((9, 9)) + 9 * np.eye(9)
        U, V, b = rng.standard_normal((9, 2)), rng.standard_normal((9, 2)), rng.standard_normal(9)
        self.assertTrue(close(lu.smw_solve(lambda y: np.linalg.solve(A, y), U, V, b), np.linalg.solve(A + U @ V.T, b)))

    def test_cholesky(self):
        B = rng.standard_normal((30, 20))
        A, b = B.T @ B, rng.standard_normal(20)
        self.assertTrue(close(chol.cholesky(A), np.linalg.cholesky(A)))
        self.assertTrue(close(chol.solve(A, b), np.linalg.solve(A, b), 1e-7))
        with self.assertRaises(chol.NotPositiveDefinite):
            chol.cholesky([[1, 2], [2, 1]])

    def test_banded(self):
        n = 50
        K, b = banded.rod(n), rng.standard_normal(n)
        x = banded.tridiag_solve(-np.ones(n), 2 * np.ones(n), -np.ones(n), b)
        self.assertTrue(close(K @ x, b))
        self.assertEqual(banded.bandwidth(K), 1)
        P = banded.plate(5)
        self.assertEqual((P.shape, P.nnz, banded.bandwidth(P.toarray())), ((25, 25), 105, 5))

    def test_sparse(self):
        P = banded.plate(4).tocoo()
        C = sparse.CSR((16, 16), P.row, P.col, P.data)
        x = rng.standard_normal(16)
        self.assertTrue(close(C.matvec(x), P @ x))
        S = banded.plate(4).tocsr()
        self.assertEqual((C.indptr, C.indices), (list(S.indptr), list(S.indices)))

    def test_fill_counts(self):
        A = banded.plate(5).toarray()
        g = sparse.graph_of(A)
        for order in (range(25), sparse.minimum_degree(g), sparse.nested_dissection(5)):
            order = list(order)
            self.assertEqual(sorted(order), list(range(25)))
            fill, nnz = sparse.eliminate(g, order)
            L = np.linalg.cholesky(A[np.ix_(order, order)])
            self.assertEqual(nnz, int((np.abs(L) > 1e-14).sum()))


class LeastSquares(unittest.TestCase):
    def test_qr_methods(self):
        A, b = rng.standard_normal((12, 5)), rng.standard_normal(12)
        for f in (qr.cgs, qr.mgs):
            Q, R = f(A)
            self.assertTrue(close(Q @ R, A) and qr.loss(Q) < 1e-12)
        vs, R = qr.householder(A)
        self.assertTrue(close(np.abs(R), np.abs(np.linalg.qr(A)[1])))
        self.assertTrue(close(qr.apply_q(vs, qr.apply_qt(vs, b)), b))
        x = np.linalg.lstsq(A, b, rcond=None)[0]
        for f in (lsq.normal_equations, lsq.by_qr, lsq.by_svd, lsq.exact):
            self.assertTrue(close(f(A, b), x, 1e-8))

    def test_square_householder(self):
        A = rng.standard_normal((4, 4))
        vs, R = qr.householder(A)
        self.assertEqual(len(vs), 3)
        self.assertTrue(close(np.column_stack([qr.apply_qt(vs, A[:, j]) for j in range(4)]), R))

    def test_givens_update(self):
        A, b = rng.standard_normal((8, 3)), rng.standard_normal(8)
        vs, R = qr.householder(A[:7])
        d = qr.apply_qt(vs, b[:7])[:3]
        R2, d2 = qr.add_row(R, d, A[7], b[7])
        self.assertTrue(close(lu.back(R2, d2), np.linalg.lstsq(A, b, rcond=None)[0]))

    def test_minimum_norm_and_ridge(self):
        A = np.array([[1.0, 1], [2, 2], [3, 3]])
        self.assertTrue(close(lsq.by_svd(A, [2.0, 4, 6]), [1, 1]))
        B, b = rng.standard_normal((10, 4)), rng.standard_normal(10)
        self.assertTrue(close(lsq.ridge(B, b, 0.7), np.linalg.solve(B.T @ B + 0.7 * np.eye(4), B.T @ b)))

    def test_longley(self):
        A, b, names = data.longley()
        x = lsq.exact(A, b)
        self.assertAlmostEqual(x[0], -3482258.63459582, places=5)        # the certified values of NIST
        self.assertAlmostEqual(x[6], 1829.15146461355, places=8)
        self.assertGreaterEqual(digits_right(lsq.by_qr(A, b), x), 7)


class Eigen(unittest.TestCase):
    K = banded.rod(6)

    def test_iterations(self):
        lam, V = np.linalg.eigh(self.K)
        v, h = eig.power(self.K, np.arange(1.0, 7), 400)
        self.assertTrue(close(h[-1], lam[-1]))
        v, h = eig.inverse(self.K, 1.5, np.arange(1.0, 7), 30)
        self.assertTrue(close(h[-1], lam[np.argmin(abs(lam - 1.5))]))
        v, h = eig.rqi(self.K, np.ones(6), 6)
        self.assertTrue(min(abs(lam - h[-1])) < 1e-12)
        Q, T = eig.orthogonal(self.K, np.eye(6)[:, :3], 400)
        self.assertTrue(close(np.diag(T), lam[::-1][:3], 1e-6))

    def test_qr_algorithm(self):
        T = eig.qr_steps(self.K, 300)[-1]
        self.assertTrue(close(np.sort(np.diag(T)), np.linalg.eigvalsh(self.K)))
        B = rng.standard_normal((25, 25))
        S = B + B.T
        Q, T = eig.tridiagonalise(S)
        self.assertTrue(close(Q @ T @ Q.T, S) and np.abs(np.tril(T, -2)).max() < 1e-12)
        lam, steps = eig.symmetric_eig(S)
        self.assertTrue(close(lam, np.linalg.eigvalsh(S)) and steps < 75)

    def test_orthogonal_iteration_is_the_qr_algorithm(self):
        for k in (1, 3, 8):
            self.assertTrue(close(eig.orthogonal(self.K, np.eye(6), k)[1], eig.qr_steps(self.K, k)[-1]))

    def test_svd(self):
        A = rng.standard_normal((9, 5))
        U, s, Vt, _ = svd.jacobi(A)
        self.assertTrue(close((U * s) @ Vt, A) and close(s, np.linalg.svd(A, compute_uv=False)) and qr.loss(U) < 1e-12)
        L = data.with_singular_values(2.0 ** -np.arange(30), m=60, seed=2)
        U, s, Vt = svd.randomized(L, 5)
        self.assertTrue(close(s, 2.0 ** -np.arange(5), 1e-5))
        self.assertTrue(np.linalg.norm(L - (U * s) @ Vt, 2) < 2.0 ** -5 * 1.01)


class Iterative(unittest.TestCase):
    A = banded.plate(8)
    b = np.random.default_rng(1).standard_normal(64)

    def test_stationary(self):
        x = spl.spsolve(self.A.tocsc(), self.b)
        zero = np.zeros(64)
        self.assertTrue(close(iterative.jacobi(self.A, self.b, zero, 500)[-1], x))
        self.assertTrue(close(iterative.gauss_seidel(self.A, self.b, zero, 250)[-1], x))
        w = 2 / (1 + np.sin(np.pi / 9))
        self.assertTrue(close(iterative.sor(self.A, self.b, zero, 70, w)[-1], x))
        self.assertTrue(close(iterative.steepest(self.A, self.b, zero, 600)[-1], x, 1e-7))

    def test_cg(self):
        x = spl.spsolve(self.A.tocsc(), self.b)
        y, n1 = iterative.cg(self.A, self.b)
        self.assertTrue(close(y, x))
        L = iterative.incomplete_cholesky(self.A)
        M = lambda r: spl.spsolve_triangular(L.T.tocsr(), spl.spsolve_triangular(L, r, lower=True), lower=False)
        y, n2 = iterative.cg(self.A, self.b, precond=M)
        self.assertTrue(close(y, x) and len(n2) < len(n1))
        z, h = iterative.cg(np.array([[4.0, 1], [1, 3]]), np.array([1.0, 2]))
        self.assertTrue(close(z, [1 / 11, 7 / 11]) and len(h) == 3)

    def test_krylov(self):
        v = np.arange(1.0, 65)
        Q, T = krylov.lanczos(self.A, v, 12, reorthogonalise=True)
        self.assertTrue(close(Q.T @ (self.A @ Q), T) and qr.loss(Q) < 1e-12)
        B = rng.standard_normal((30, 30)) + 8 * np.eye(30)
        c = rng.standard_normal(30)
        Q, H = krylov.arnoldi(B, c, 9)
        self.assertTrue(close(B @ Q[:, :9], Q @ H))
        x, r = krylov.gmres(B, c, 30)
        self.assertTrue(close(x, np.linalg.solve(B, c)) and all(a >= b - 1e-12 for a, b in zip(r, r[1:])))
        y, info = spl.gmres(B, c, rtol=1e-12, restart=30)
        self.assertTrue(close(x, y, 1e-8))


class Multigrid(unittest.TestCase):
    def test_solve(self):
        f = np.random.default_rng(3).standard_normal((31, 31))
        P = banded.plate(31)
        B = banded.block(3)
        self.assertEqual((B.shape, B.nnz, B.sum()), ((27, 27), 27 * 7 - 6 * 9, 54.0))
        self.assertTrue(close(multigrid.apply(f).ravel(), P @ f.ravel()))
        u, norms = multigrid.solve(f, tol=1e-10)
        self.assertTrue(close(u.ravel(), spl.spsolve(P.tocsc(), f.ravel()), 1e-8) and len(norms) < 20)


class Data(unittest.TestCase):
    def test_shapes(self):
        self.assertEqual(data.photo().shape, (200, 300))
        X, y = data.digits()
        self.assertEqual((X.shape, y[:5].tolist()), ((1797, 64), [0, 1, 2, 3, 4]))
        G = data.web(500)
        self.assertEqual(G.diagonal().sum(), 0)
        self.assertTrue(close(sl.hilbert(5), data.hilbert(5)))
        self.assertTrue(close(np.linalg.svd(data.with_singular_values([3, 2, 1], 6), compute_uv=False), [3, 2, 1]))


if __name__ == "__main__":
    unittest.main()
