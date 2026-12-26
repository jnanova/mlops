"""conv.py (Lab 7): the convolutional layer written three ways and checked against PyTorch; pooling; what a layer
costs; how far a unit sees; and the backward pass of a convolution as one more matrix product.

    out_size(n, k, s, p)                    the output length of a convolution or pooling along one axis
    conv2d_loops(x, w, b, stride, padding)  the definition, with loops: N x C x H x W input, O x C x k x k kernels
    im2col(x, k, stride, padding)           every k x k patch of every channel as one column: N x (C k k) x L
    conv2d_im2col(x, w, b, stride, padding) the convolution as one matrix product
    maxpool2d(x, k)                         max pooling with a k x k window and stride k
    receptive_field(layers)                 (size, jump) of a stack of layers given as (kernel, stride)
    conv_cost(c_in, c_out, k, h_out, w_out) (parameters, multiply-adds) of one convolutional layer
    weight_grad(x, grad_out, k, stride, padding)  dL/dW of a convolution, from im2col and grad_out
"""
import torch


def out_size(n, k, s=1, p=0):
    """floor((n + 2p - k) / s) + 1."""
    # TODO 7.1: The size of the output
    raise NotImplementedError("TODO 7.1")


def conv2d_loops(x, w, b=None, stride=1, padding=0):
    """The definition (a cross-correlation, as in every deep learning library):
    y[n, o, i, j] = b[o] + sum over c, u, v of x_pad[n, c, i s + u, j s + v] w[o, c, u, v].
    Pad x with zeros (torch.nn.functional.pad, padding on each side), then loop over n, o, i and j, and compute the
    sum over c, u and v of one patch times one kernel with (patch * w[o]).sum(). For small inputs only."""
    # TODO 7.2: Convolution by its definition, with loops
    raise NotImplementedError("TODO 7.2")


def im2col(x, k, stride=1, padding=0):
    """Pad x; then, for each offset (c, u, v) of the kernel, the slice xp[:, c, u : u + s (Ho - 1) + 1 : s,
    v : v + s (Wo - 1) + 1 : s], which holds that pixel of every patch, flattened to N x (Ho Wo). Stack the C k k
    slices in the order c, u, v along axis 1: N x (C k k) x (Ho Wo). The same as torch.nn.functional.unfold."""
    # TODO 7.3: im2col: every patch as a column
    raise NotImplementedError("TODO 7.3")


def conv2d_im2col(x, w, b=None, stride=1, padding=0):
    """cols = im2col(x, k, stride, padding), N x (C k k) x L; W = w.reshape(O, C k k); y = W @ cols (broadcast over
    N), plus b as O x 1; reshape to N x O x Ho x Wo."""
    # TODO 7.4: Convolution as one matrix product
    raise NotImplementedError("TODO 7.4")


def maxpool2d(x, k=2):
    """Non-overlapping k x k windows (stride k; H and W divisible by k): reshape N x C x H x W to
    N x C x H/k x k x W/k x k and take the max over axes 3 and 5. No loop."""
    # TODO 7.5: Max pooling by reshaping
    raise NotImplementedError("TODO 7.5")


def receptive_field(layers):
    """layers: a list of (kernel, stride) from the input up. Start with size r = 1 and jump j = 1 (the distance, in
    input pixels, between neighbouring units). For each layer: r = r + (k - 1) j, then j = j s. Return (r, j)."""
    # TODO 7.6: How far a unit sees
    raise NotImplementedError("TODO 7.6")


def conv_cost(c_in, c_out, k, h_out, w_out, bias=True):
    """Parameters: c_out c_in k k weights, plus c_out biases if bias. Multiply-adds: one for each weight at each
    output position, c_out c_in k k h_out w_out. Return (parameters, multiply-adds)."""
    # TODO 7.7: What a layer costs
    raise NotImplementedError("TODO 7.7")


def weight_grad(x, grad_out, k, stride=1, padding=0):
    """y = W cols for each image, so dL/dW = sum over the images of grad_out_n (O x L) times cols_n^T (L x C k k).
    grad_out is N x O x Ho x Wo. Return dL/dW shaped O x C x k x k."""
    # TODO 7.8: The weight gradient: one more matrix product
    raise NotImplementedError("TODO 7.8")
