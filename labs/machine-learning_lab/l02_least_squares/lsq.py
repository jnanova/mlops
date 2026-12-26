"""lsq.py (Lab 2): least squares three ways, and the first pipeline.

The data come from mlhelp.linear (y = 3 + X @ w + noise, with w known) and mlhelp.curve. Each way of solving the
same problem must give the same weights; the differences between them are in cost and in numerical safety.

    design(X)                           the design matrix: a column of ones, then the columns of X
    normal_equations(X, y)              weights [w0, w1, ...] from (A^T A) w = A^T y
    qr_solve(X, y)                      the same weights from A = QR, by solving R w = Q^T y
    standardise(X)                      (Z, mean, sd): each column of X with mean 0 and standard deviation 1
    gradient_descent(X, y, lr, steps)   (weights, losses): batch gradient descent on the mean squared error
    sklearn_fits(X, y)                  LinearRegression, and SGDRegressor after StandardScaler, both fitted
    poly_pipeline(degree)               PolynomialFeatures -> StandardScaler -> LinearRegression, as a Pipeline
    condition_numbers(x, degrees)       the condition number of the polynomial design, raw and standardised
"""
import numpy as np
from sklearn.linear_model import LinearRegression, SGDRegressor
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler


def design(X):
    """A = [1 | X]: shape (n, d + 1)."""
    # TODO 2.1: The design matrix: a column of ones for the intercept
    raise NotImplementedError("TODO 2.1")


def normal_equations(X, y):
    """The least-squares weights from the normal equations, solved with np.linalg.solve (never with an inverse)."""
    # TODO 2.2: The normal equations
    raise NotImplementedError("TODO 2.2")


def qr_solve(X, y):
    """The least-squares weights from the reduced QR factorisation of the design matrix (np.linalg.qr), then the
    triangular system R w = Q^T y (np.linalg.solve is enough here)."""
    # TODO 2.3: Least squares through QR
    raise NotImplementedError("TODO 2.3")


def standardise(X):
    """(Z, mean, sd), with Z = (X - mean) / sd column by column; sd is the population standard deviation (ddof 0),
    as StandardScaler uses."""
    # TODO 2.4: Standardising the columns
    raise NotImplementedError("TODO 2.4")


def gradient_descent(X, y, lr=0.1, steps=200):
    """Batch gradient descent on L(w) = mean((A w - y)^2), A = design(X), starting from w = 0. Each step:
    w <- w - lr * (2 / n) A^T (A w - y). Returns (w, losses), losses[i] = L(w) before step i (a list of length
    steps)."""
    # TODO 2.5: Gradient descent, written out
    raise NotImplementedError("TODO 2.5")


def sklearn_fits(X, y):
    """(lin, sgd): LinearRegression fitted to X, y; and make_pipeline(StandardScaler(), SGDRegressor(max_iter=1000,
    tol=1e-6, random_state=0)) fitted to X, y."""
    # TODO 2.6: The same model in scikit-learn: exact and stochastic
    raise NotImplementedError("TODO 2.6")


def poly_pipeline(degree):
    """A Pipeline with the named steps "poly" (PolynomialFeatures(degree, include_bias=False)), "scale"
    (StandardScaler()) and "lin" (LinearRegression())."""
    # TODO 2.7: A pipeline with named steps
    raise NotImplementedError("TODO 2.7")


def condition_numbers(x, degrees):
    """{degree: (raw, standardised)}: np.linalg.cond of the polynomial features x, x^2, ..., x^degree (no column of
    ones), as they are and after standardise."""
    # TODO 2.8: Conditioning: why the columns are standardised
    raise NotImplementedError("TODO 2.8")
