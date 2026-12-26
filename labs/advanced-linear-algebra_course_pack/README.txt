Mathematics for AI: Advanced Linear Algebra: the course pack
============================================================

This pack holds the Python programs that the notes run: a short, readable version of every method of the course
(floating-point experiments, LU, Cholesky, banded and sparse solvers, QR, least squares, eigenvalues, the SVD and
iterative methods), the data of the examples, and tests.

What you need: Python 3.11 or later with NumPy, SciPy and Matplotlib:

    pip install numpy scipy matplotlib

Install: unpack the archive and work in its folder, or put the folder on PYTHONPATH:

    tar xzf advanced-linear-algebra_course_pack.tar.gz
    cd advanced-linear-algebra_course_pack
    python3 -m unittest -q tests.test_all     # the tests of every module

Try it:

    python3
    >>> from nla import show, lu
    >>> p, F = lu.lu([[2, 1, -1], [4, 1, 0], [-2, 2, 1]])
    >>> show(F)

The modules
-----------
nla/fp.py          arithmetic with a few digits, a toy number system, compensated summation
nla/norms.py       matrix norms, condition numbers, an estimate of the condition number without the inverse
nla/cache.py       a small simulator of a cache, to count memory traffic
nla/lu.py          triangular solves, LU with and without pivoting, LU in blocks, refinement, updated systems
nla/chol.py        Cholesky factorisation
nla/banded.py      the warm rod, plate and block, elimination for a tridiagonal matrix
nla/sparse.py      compressed sparse rows, fill-in, minimum degree, nested dissection
nla/qr.py          Gram-Schmidt (classical and modified), Householder, Givens
nla/lsq.py         least squares four ways, ridge, and the exact answer in fractions
nla/eig.py         power, inverse and Rayleigh quotient iteration, the QR algorithm
nla/svd.py         the SVD by one-sided Jacobi, low-rank approximation, the randomised SVD
nla/iterative.py   Jacobi, Gauss-Seidel, SOR, steepest descent, conjugate gradients, incomplete Cholesky
nla/krylov.py      Lanczos, Arnoldi, GMRES
nla/multigrid.py   a V-cycle for the warm plate
nla/data.py        the data below, and functions that make test matrices
tests/             the tests

The data (nla/data)
-------------------
longley.csv        J. W. Longley (1967), 16 years of the economy of the United States: public domain (NIST Statistical
                   Reference Datasets). Used since 1967 to test programs for least squares.
digits.npz         1,797 handwritten digits, 8 x 8 grey values each: E. Alpaydin and C. Kaynak, Optical Recognition of
                   Handwritten Digits, UCI Machine Learning Repository (1998), licence CC BY 4.0.
photo.npy          a coffee cup, 200 x 300 grey values: photograph by R. Michetti, CC0 (no copyright), made grey and
                   smaller.

The programs are for learning: they favour clear code over speed. In real work, use the routine of NumPy or SciPy that
each docstring names. MIT licence for the programs (LICENSE).
