"""The data of the course, and functions that make test problems. Nothing is downloaded."""
import os

import numpy as np

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def longley():
    """The Longley data (1967): 16 years of the economy of the United States, 1947 to 1962.

    Returns A (a column of ones and six measurements), b (people employed, in thousands) and the names of the columns."""
    path = os.path.join(DATA, "longley.csv")
    with open(path, encoding="utf-8") as f:
        names = f.readline().strip().split(",")
    T = np.loadtxt(path, delimiter=",", skiprows=1)
    return np.column_stack([np.ones(len(T)), T[:, 1:]]), T[:, 0], ["constant"] + names[1:]


def photo():
    """A grey photograph of a coffee cup, 200 x 300, values 0 (black) to 255 (white)."""
    return np.load(os.path.join(DATA, "photo.npy")).astype(float)


def digits():
    """1,797 handwritten digits, one per row: 64 grey values (8 x 8, 0 to 16), and the digit that was written."""
    z = np.load(os.path.join(DATA, "digits.npz"))
    return z["images"].astype(float), z["labels"].astype(int)


def hilbert(n):
    """The Hilbert matrix, with entries 1 / (i + j - 1): the classic ill-conditioned matrix."""
    i = np.arange(1, n + 1)
    return 1.0 / (i[:, None] + i[None, :] - 1)


def with_singular_values(s, m=None, seed=0):
    """A random m x n matrix whose singular values are exactly the numbers s (n = len(s))."""
    s = np.asarray(s, dtype=float)
    n = len(s)
    m = m or n
    rng = np.random.default_rng(seed)
    U, _ = np.linalg.qr(rng.standard_normal((m, n)))
    V, _ = np.linalg.qr(rng.standard_normal((n, n)))
    return (U * s) @ V.T


def blur(n, width=2.0):
    """The matrix that blurs a signal of n numbers: each output is a weighted mean of its neighbours (Gaussian weights)."""
    i = np.arange(n)
    B = np.exp(-0.5 * ((i[:, None] - i[None, :]) / width) ** 2)
    return B / B.sum(axis=1, keepdims=True)


def web(n=20000, links=8, seed=1):
    """A made-up web of n pages. Page j links to about `links` pages, more often to pages that are already popular; one
    page in ten has no links at all. Returns the sparse matrix G with G[i, j] = 1 when page j links to page i."""
    import scipy.sparse as sp
    rng = np.random.default_rng(seed)
    rows, cols = [], []
    ends = [0]                                             # every page once, and once more for each link to it
    for j in range(1, n):
        if rng.random() < 0.9:
            k = min(j, 1 + int(rng.integers(2 * links - 1)))
            picks = rng.integers(0, len(ends), size=k)
            to = {ends[p] for p in picks} - {j}
            for i in to:
                rows.append(i)
                cols.append(j)
                ends.append(i)
            if rng.random() < 0.3 and to:                  # some links are returned
                i = min(to)
                rows.append(j)
                cols.append(i)
        ends.append(j)
    G = sp.csr_array((np.ones(len(rows)), (rows, cols)), shape=(n, n))
    G.sum_duplicates()
    G.data[:] = 1.0
    return G
