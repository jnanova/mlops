"""colour.py (Session 20): colour that works for every reader, and labels that need no legend.

    to_linear(rgb)              sRGB values (0 to 1) as linear light
    simulate(rgb, kind)         what a reader with protanopia, deuteranopia or tritanopia sees (Machado et al.,
                                2009), or the colour printed in grey
    to_lab(rgb)                 CIE L*a*b* coordinates, in which distance is roughly perceived difference (given)
    min_delta_e(colours, kind)  the smallest difference between two colours of a palette, as a reader sees them
    palette_table(palettes)     that smallest difference for each palette and each kind of reader
    direct_labels(ax)           each line named at its end, instead of in a legend
"""
import numpy as np
import pandas as pd
from matplotlib.colors import to_rgb

# Machado, Oliveira and Fernandes (2009), severity 1.0; they act on linear RGB
MACHADO = {
    "protan": np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216],
                        [-0.003882, -0.048116, 1.051998]]),
    "deutan": np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413],
                        [-0.011820, 0.042940, 0.968881]]),
    "tritan": np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602],
                        [0.004733, 0.691367, 0.303900]]),
}
KINDS = ["normal", "protan", "deutan", "tritan", "grey"]
RGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                       [0.0193339, 0.1191920, 0.9503041]])
WHITE = np.array([0.95047, 1.0, 1.08883])


def to_linear(rgb):
    """sRGB components (an array of values from 0 to 1) as linear light: c / 12.92 where c <= 0.04045, otherwise
    ((c + 0.055) / 1.055) ** 2.4."""
    # TODO 20.1: From sRGB to linear light
    raise NotImplementedError("TODO 20.1")


def to_srgb(lin):
    """Linear light back to sRGB components (given)."""
    c = np.clip(np.asarray(lin, dtype=float), 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def simulate(rgb, kind):
    """rgb: an array of colours, shape (n, 3), sRGB from 0 to 1. Returns the colours as seen: "normal" as they are;
    "protan", "deutan", "tritan": each linear colour multiplied by the matrix of MACHADO (as a column vector),
    clipped to 0 to 1, back to sRGB; "grey": the luminance Y = 0.2126 R + 0.7152 G + 0.0722 B of the linear
    colour, back to sRGB, in all three components."""
    # TODO 20.2: See a palette as another reader sees it
    raise NotImplementedError("TODO 20.2")


def to_lab(rgb):
    """CIE L*a*b* (D65) of sRGB colours of shape (n, 3) (given)."""
    xyz = to_linear(rgb) @ RGB_TO_XYZ.T / WHITE
    d = 6 / 29
    f = np.where(xyz > d ** 3, np.cbrt(xyz), xyz / (3 * d * d) + 4 / 29)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], axis=1)


def min_delta_e(colours, kind="normal"):
    """The smallest distance in L*a*b* (Delta E 1976) between two different colours of colours (a list of colour
    names or hex strings), after simulate(..., kind)."""
    # TODO 20.3: How close are the two closest colours?
    raise NotImplementedError("TODO 20.3")


def palette_table(palettes):
    """A DataFrame: one row per palette of palettes (a dict name -> list of colours), one column per kind of KINDS,
    holding min_delta_e of that palette for that kind."""
    # TODO 20.4: Every palette, for every reader
    raise NotImplementedError("TODO 20.4")


def direct_labels(ax, dx=0.01, gap=0.05):
    """Writes the label of each line of ax (lines whose label does not start with "_") just right of its last
    point (dx of the width of the x range to the right), in the line's colour; where two labels would be closer
    than gap of the height of the y range, the upper one is moved up (going from the lowest label to the
    highest); removes the legend, if any; returns ax."""
    # TODO 20.5: Name the lines where they end
    raise NotImplementedError("TODO 20.5")
