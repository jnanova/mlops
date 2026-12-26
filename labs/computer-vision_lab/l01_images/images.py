"""images.py (Lab 1): an image as the computer holds it: an array of numbers, its colour spaces, its histogram, and
the point operations that change every pixel on its own.

    to_float(img)                  uint8 values 0..255 -> float32 values in [0, 1]
    to_uint8(x)                    float values in [0, 1] -> uint8, rounded to the nearest level, clipped
    luma(rgb)                      the grey value Y = 0.299 R + 0.587 G + 0.114 B of every pixel (ITU-R BT.601)
    srgb_to_linear(x), linear_to_srgb(y)   undo and redo the gamma curve of sRGB (values in [0, 1])
    rgb_to_hsv(x)                  hue, saturation and value of every pixel, each in [0, 1]
    histogram(grey), cdf(h)        the counts of the 256 grey levels, and their running share
    equalise(grey)                 histogram equalisation: each level moved to its share of the pixels below it
    adjust(x, brightness, contrast, gamma)   the three point operations of photometric augmentation
    otsu(grey)                     the threshold that best splits the grey levels into two groups
    channel_stats(images)          the mean and standard deviation of each channel over many images
"""
import numpy as np


def to_float(img):
    """img: a uint8 array of any shape. Return a float32 array of the same shape with values img / 255."""
    return np.asarray(img, dtype=np.float32) / 255.0


def to_uint8(x):
    """x: floats meant to lie in [0, 1]. Return uint8 levels: x * 255 rounded to the nearest whole number, with
    values below 0 or above 255 clipped (never wrapped round)."""
    return np.clip(np.rint(np.asarray(x, dtype=np.float64) * 255.0), 0, 255).astype(np.uint8)


def luma(rgb):
    """rgb: an array (..., 3), uint8 or float. Return the luma Y = 0.299 R + 0.587 G + 0.114 B of every pixel, an
    array (...) of float64. One matrix product, no loop."""
    # TODO 1.1: Grey from colour
    raise NotImplementedError("TODO 1.1")


def srgb_to_linear(x):
    """x: sRGB values in [0, 1]. Return linear light: x / 12.92 where x <= 0.04045, else ((x + 0.055) / 1.055) ** 2.4.
    """
    # TODO 1.2: Undoing the gamma of sRGB
    raise NotImplementedError("TODO 1.2")


def linear_to_srgb(y):
    """The inverse of srgb_to_linear: 12.92 y where y <= 0.0031308, else 1.055 y ** (1 / 2.4) - 0.055."""
    # TODO 1.3: Redoing the gamma of sRGB
    raise NotImplementedError("TODO 1.3")


def rgb_to_hsv(x):
    """x: floats (..., 3) in [0, 1]. Return (..., 3): value V = max(R, G, B); saturation S = (V - min) / V (0 where
    V = 0); hue H in [0, 1): with C = V - min, H = ((G - B) / C mod 6) / 6 where R is the maximum, ((B - R) / C + 2) / 6
    where G is, ((R - G) / C + 4) / 6 where B is, and 0 where C = 0 (a grey pixel has no hue). Where two channels tie
    for the maximum, R wins over G and G over B."""
    # TODO 1.4: Hue, saturation and value
    raise NotImplementedError("TODO 1.4")


def histogram(grey):
    """grey: uint8 levels of any shape. Return 256 counts (int64): how many pixels have each level 0..255."""
    return np.bincount(np.asarray(grey, dtype=np.uint8).ravel(), minlength=256).astype(np.int64)


def cdf(h):
    """h: counts. Return the cumulative distribution: entry k is the share of pixels with a level of k or less."""
    # TODO 1.5: The running share of the histogram
    raise NotImplementedError("TODO 1.5")


def equalise(grey):
    """Histogram equalisation of uint8 levels. With F the cdf of the image and F_min its value at the darkest level
    present, level k becomes round(255 (F(k) - F_min) / (1 - F_min)): the darkest level present goes to 0, the
    brightest to 255. Return uint8 of the same shape (an image with a single level is returned unchanged)."""
    # TODO 1.6: Histogram equalisation
    raise NotImplementedError("TODO 1.6")


def adjust(x, brightness=0.0, contrast=1.0, gamma=1.0):
    """Three point operations on floats in [0, 1], in this order: contrast about the middle grey
    (x - 0.5) * contrast + 0.5, then brightness added, then the result clipped to [0, 1], then raised to the power
    gamma. Return float64 of the same shape."""
    # TODO 1.7: Brightness, contrast and gamma
    raise NotImplementedError("TODO 1.7")


def otsu(grey):
    """Otsu's threshold of uint8 levels: the t in 1..255 that maximises the between-class variance
    w0 w1 (m0 - m1)^2 of the two groups level < t and level >= t (w the share of pixels in a group, m its mean
    level). If several t give the same largest value, return the smallest. Compute all t at once from cumulative
    sums of the histogram."""
    # TODO 1.8: Otsu's threshold
    raise NotImplementedError("TODO 1.8")


def channel_stats(images):
    """images: an iterable of uint8 arrays (H, W, 3) of any sizes. Return (mean, std), two arrays of 3 floats: the
    mean and the standard deviation of each channel over every pixel of every image, on the scale [0, 1]. Read each
    image once and keep only running sums (in float64), so that the images need not fit in memory together."""
    # TODO 1.9: Statistics of the channels
    raise NotImplementedError("TODO 1.9")
