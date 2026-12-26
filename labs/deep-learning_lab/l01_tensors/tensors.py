"""tensors.py (Lab 1): tensors, broadcasting and automatic differentiation in PyTorch, and the network with one
hidden layer of Advanced Machine Learning (Lab 13 there, in NumPy) written again with tensors.

    standardise(X)               every column of X to mean 0 and standard deviation 1, without a loop
    sq_dists(A, B)               the squared distances between every row of A and every row of B, without a loop
    softmax(Z, dim)              the softmax along dim, safe for very large and very small scores
    numeric_grad(f, x, eps)      the gradient of a scalar function f at x by central differences
    autograd_grad(f, x)          the same gradient, from PyTorch's autograd
    init(d, hidden, seed)        W1, b1, W2, b2 of a network d -> hidden (ReLU) -> 1 (sigmoid), float64 (given)
    forward(P, X)                (p, cache): the probabilities of class 1 and what the backward pass needs
    bce(p, y)                    the mean cross-entropy (log loss) of probabilities p for labels y
    manual_backward(P, cache, y) the gradients written out by hand, as in Advanced Machine Learning
    autograd_backward(P, X, y)   the same gradients from autograd
"""
import math

import torch


def standardise(X):
    """X is n x d. Return (X - mean) / sd, with the mean and the standard deviation (with n - 1, unbiased=True,
    the default of torch.std) of each column. Use broadcasting: the means are a row of d values that PyTorch
    stretches over the n rows. No Python loop."""
    # TODO 1.1: Standardise the columns, by broadcasting
    raise NotImplementedError("TODO 1.1")


def sq_dists(A, B):
    """A is m x d and B is n x d. Return the m x n matrix of ||a_i - b_j||^2, computed as
    ||a_i||^2 + ||b_j||^2 - 2 a_i . b_j: a column of m norms, a row of n norms and one matrix product.
    Clamp the result at 0 (rounding can make a distance of 0 come out as -1e-15)."""
    # TODO 1.2: All the distances at once: norms and a matrix product
    raise NotImplementedError("TODO 1.2")


def softmax(Z, dim=-1):
    """exp(z) / sum exp(z) along dim. Subtract the largest score along dim first (keepdim=True): the result is the
    same, and exp never overflows."""
    # TODO 1.3: A softmax that does not overflow
    raise NotImplementedError("TODO 1.3")


def numeric_grad(f, x, eps=1e-6):
    """f takes a tensor shaped like x and returns a 0-dimensional tensor. For each entry x[i] (in x.reshape(-1)):
    (f(x + eps e_i) - f(x - eps e_i)) / (2 eps). Work on a float64 copy of x and never change x itself. Return a
    float64 tensor shaped like x."""
    # TODO 1.4: The gradient by central differences
    raise NotImplementedError("TODO 1.4")


def autograd_grad(f, x):
    """The same gradient from autograd: a float64 copy of x that requires grad (detach, to, clone,
    requires_grad_), f of it, backward, and the copy's .grad."""
    # TODO 1.5: The same gradient from autograd
    raise NotImplementedError("TODO 1.5")


def init(d, hidden, seed=0):
    """Given: He initialisation for the hidden layer, Xavier's for the output, biases 0, all float64."""
    g = torch.Generator().manual_seed(seed)
    return {"W1": torch.randn(d, hidden, generator=g, dtype=torch.float64) * math.sqrt(2 / d),
            "b1": torch.zeros(hidden, dtype=torch.float64),
            "W2": torch.randn(hidden, 1, generator=g, dtype=torch.float64) * math.sqrt(1 / hidden),
            "b2": torch.zeros(1, dtype=torch.float64)}


def forward(P, X):
    """z1 = X W1 + b1; a1 = relu(z1); z2 = (a1 W2 + b2) as a flat vector; p = sigmoid(z2). Return
    (p, cache) with cache a dict of X, z1, a1 and p."""
    # TODO 1.6: The forward pass, with tensors
    raise NotImplementedError("TODO 1.6")


def bce(p, y):
    """Given: - mean of y log p + (1 - y) log(1 - p), with p kept inside [1e-12, 1 - 1e-12]."""
    p = p.clamp(1e-12, 1 - 1e-12)
    return -(y * torch.log(p) + (1 - y) * torch.log(1 - p)).mean()


def manual_backward(P, cache, y):
    """The backward pass of Advanced Machine Learning, in tensors, with no autograd. With n rows:
    dz2 = (p - y) / n as a column; dW2 = a1^T dz2; db2 = the sum of dz2 (shape 1); da1 = dz2 W2^T;
    dz1 = da1 where z1 > 0, else 0; dW1 = X^T dz1; db1 = the column sums of dz1. A dict with W1, b1, W2, b2."""
    # TODO 1.7: The backward pass written out, in tensors
    raise NotImplementedError("TODO 1.7")


def autograd_backward(P, X, y):
    """The same gradients from autograd: a copy of each parameter that requires grad, forward, bce, backward;
    return a dict of the copies' .grad. P itself must not change and must not start requiring grad."""
    # TODO 1.8: The same gradients from autograd
    raise NotImplementedError("TODO 1.8")
