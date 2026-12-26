"""filters.py (Lab 2): filtering as convolution, edges, and changes of scale, on grey images held as PyTorch tensors
of shape (H, W) and dtype float64 (or float32).

    correlate(img, k)               the correlation of img with the kernel k, zero padding, output the size of img
    gaussian_kernel1d(sigma)        the 1-D Gaussian of standard deviation sigma, radius int(3 sigma + 0.5), sum 1
    gaussian_blur(img, sigma)       a Gaussian blur as two 1-D passes (rows, then columns), borders mirrored
    median_filter(img, size)        the median of each size x size neighbourhood, borders mirrored
    sobel(img)                      the Sobel derivatives (gx, gy) of a grey image, borders mirrored
    nonmax_suppress(gx, gy)         the gradient magnitude, kept only where it is a maximum across the edge
    hysteresis(strength, low, high) edge pixels: strong ones, and weak ones joined to a strong one
    canny(img, sigma, low, high)    Canny's edge detector: blur, Sobel, thin, hysteresis
    downsample(img, factor, smooth) keep every factor-th pixel, after a Gaussian blur when smooth is True
    pyramid(img, levels)            a Gaussian pyramid: the image, then blurred and halved, again and again
"""
import numpy as np
import torch
import torch.nn.functional as F
from scipy import ndimage

SOBEL_X = [[-1.0, 0.0, 1.0], [-2.0, 0.0, 2.0], [-1.0, 0.0, 1.0]]


def correlate(img, k):
    """img: (H, W); k: (kh, kw) with odd sides. out[y, x] = sum over i, j of k[i, j] * img[y + i - kh//2,
    x + j - kw//2], pixels outside the image counted as 0. Loop over the kh * kw entries of the kernel and add whole
    shifted copies of the padded image: no loop over pixels."""
    # TODO 2.1: Correlation by shifted copies
    raise NotImplementedError("TODO 2.1")


def gaussian_kernel1d(sigma, dtype=torch.float64):
    """The 1-D Gaussian exp(-x^2 / (2 sigma^2)) at x = -r..r with r = int(3 sigma + 0.5), divided by its sum."""
    # TODO 2.2: The Gaussian kernel
    raise NotImplementedError("TODO 2.2")


def gaussian_blur(img, sigma):
    """img: (H, W). Blur with gaussian_kernel1d(sigma) along each row, then along each column, by F.conv2d with
    kernels of shape (1, 1, 1, n) and (1, 1, n, 1). Mirror the borders first (F.pad with mode "reflect": d c b | a b c
    d), so that the output has the size of img."""
    # TODO 2.3: A separable blur
    raise NotImplementedError("TODO 2.3")


def median_filter(img, size=3):
    """img: (H, W). The median of each size x size neighbourhood (size odd), borders mirrored. Cut out every
    neighbourhood at once with F.unfold (as in the convolution by hand of the deep learning course), then take the
    median of each column."""
    # TODO 2.4: The median filter
    raise NotImplementedError("TODO 2.4")


def sobel(img):
    """img: (H, W). Return (gx, gy): the correlation of the mirrored image with SOBEL_X (change from left to right)
    and with its transpose (change from top to bottom), each (H, W)."""
    # TODO 2.5: Sobel derivatives
    raise NotImplementedError("TODO 2.5")


def nonmax_suppress(gx, gy):
    """The magnitude sqrt(gx^2 + gy^2), kept only where it is a maximum along the gradient, and set to 0 elsewhere.
    The direction of the gradient, atan2(gy, gx) with y pointing down, is rounded to the nearest of 0, 45, 90 and
    135 degrees (modulo 180), whose neighbours (ahead, behind) are (right, left), (down-right, up-left), (down, up)
    and (down-left, up-right). Keep a pixel if its magnitude is larger than the neighbour ahead and at least as large
    as the one behind: this breaks ties, so that an edge that falls between two pixels gives a line one pixel wide.
    Pixels on the border of the image are set to 0."""
    # TODO 2.6: Thin edges: non-maximum suppression
    raise NotImplementedError("TODO 2.6")


def hysteresis(strength, low, high):
    """strength: (H, W) after non-maximum suppression. A pixel is an edge if its strength is >= high, or if it is
    >= low and joined to such a pixel through pixels >= low (8 neighbours). Label the pixels >= low in connected
    pieces with scipy.ndimage.label (structure: a 3 x 3 block of ones) and keep the pieces that hold a strong pixel.
    Return a bool tensor (H, W)."""
    # TODO 2.7: Hysteresis
    raise NotImplementedError("TODO 2.7")


def canny(img, sigma=1.0, low=0.1, high=0.2):
    """Canny's detector on a grey image with values in [0, 1]: gaussian_blur, sobel, nonmax_suppress, then
    hysteresis with the thresholds low and high taken as fractions of the largest strength. A bool tensor."""
    # TODO 2.8: Canny's edge detector
    raise NotImplementedError("TODO 2.8")


def downsample(img, factor, smooth=True):
    """img: (H, W). Keep the pixels img[factor // 2::factor, factor // 2::factor] (one in each factor x factor
    block). With smooth, blur first with sigma = factor / 2, which removes most of the detail finer than the new
    pixels."""
    # TODO 2.9: Subsampling, with and without smoothing
    raise NotImplementedError("TODO 2.9")


def pyramid(img, levels=4):
    """A list of levels images: img itself, then each one downsample(previous, 2, smooth=True)."""
    # TODO 2.10: A Gaussian pyramid
    raise NotImplementedError("TODO 2.10")
