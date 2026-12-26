"""hog.py (Lab 4): the histogram of oriented gradients (HOG; Dalal and Triggs, 2005), the hand-made feature that
led recognition before 2012, written step by step so that it equals skimage.feature.hog.

    gradients(img)                         central differences; the gradient's length and its direction in [0, 180)
    cell_histograms(mag, ori, cell, bins)  for each cell of cell x cell pixels, a histogram of directions in which
                                           each pixel votes with its gradient's length
    hog_features(img, cell, block, bins)   the cells grouped into overlapping blocks, each block normalised
                                           (L2-Hys), all joined into one long vector
    hog_split(names, size)                 the HOG vectors of many images (grey, square crops of size x size)
img is a grey image, a float64 tensor (H, W).
"""
import os
import sys

import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import cv  # noqa: E402


def gradients(img):
    """The derivatives by central differences, NOT halved: gy[i, j] = img[i + 1, j] - img[i - 1, j] (down the rows)
    and gx[i, j] = img[i, j + 1] - img[i, j - 1] (along a row), set to 0 on the first and last row (for gy) and
    the first and last column (for gx). Return (mag, ori): mag = sqrt(gx^2 + gy^2); ori = the direction of (gx, gy)
    in degrees, atan2(gy, gx), taken modulo 180 (a dark-to-light edge and a light-to-dark edge of the same line
    count as one direction: "unsigned" gradients), in [0, 180)."""
    # TODO 4.1: Gradients for HOG
    raise NotImplementedError("TODO 4.1")


def cell_histograms(mag, ori, cell=8, bins=9):
    """Cut the image into cells of cell x cell pixels, starting at the top-left corner (rows and columns left over at
    the bottom and the right are not used). In each cell, a histogram of bins bins of width 180 / bins degrees:
    bin k holds the directions in [k w, (k + 1) w). Each pixel adds its mag to the bin of its ori (no sharing
    between neighbouring bins). Divide each histogram by the number of pixels of a cell. Return (Hc, Wc, bins),
    Hc = H // cell, Wc = W // cell. Vectorised: a one-hot tensor of bins, times mag, summed over each cell."""
    # TODO 4.2: Histograms of directions in cells
    raise NotImplementedError("TODO 4.2")


def hog_features(img, cell=8, block=2, bins=9, eps=1e-5):
    """The HOG vector of img. Blocks are block x block cells, one starting at every cell where a whole block fits
    (so blocks overlap). Each block's block * block * bins numbers v are normalised by L2-Hys: v / sqrt(|v|^2 +
    eps^2), then clipped at 0.2, then normalised again the same way. Join the blocks in the order of their rows,
    then their columns; within a block, cells row by row, each cell's bins in order. Return a 1-D tensor of
    (Hc - block + 1) (Wc - block + 1) block^2 bins numbers. (Tensor.unfold cuts all the blocks at once.)"""
    # TODO 4.3: Normalised blocks: the HOG vector
    raise NotImplementedError("TODO 4.3")


def square_grey(name, size):
    """The grey version (luma, Lab 1) of an image's centre square, resized to size x size, float64 in [0, 1]."""
    x = cv.read_image(name).double() / 255
    _, H, W = x.shape
    s = min(H, W)
    top, left = (H - s) // 2, (W - s) // 2
    x = x[:, top:top + s, left:left + s]
    x = F.interpolate(x[None], size=(size, size), mode="bilinear", align_corners=False, antialias=True)[0]
    return torch.tensordot(torch.tensor([0.299, 0.587, 0.114], dtype=torch.float64), x, 1)


def hog_split(names, size=96, **kw):
    """A (len(names), D) float32 tensor of the HOG vectors of the images."""
    return torch.stack([hog_features(square_grey(n, size), **kw).float() for n in names])
