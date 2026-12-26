"""eda.py (Session 17): asking questions of the data. Outliers, the make-up of a food, and a suspicion tested.

    iqr_outliers(x, k)       True for values more than k IQR outside the quartiles (Tukey's fences)
    robust_z(x)              distance from the median in units of the scaled MAD
    energy_shares(p)         the shares of energy from fat, carbohydrates and protein
    kj_typed_as_kcal(p)      products whose energy looks like kJ written in the kcal field, and the reverse
    composition_plot(p, groups, colours)   each product as a point: share of energy from fat against carbohydrates
"""
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

KJ_PER_KCAL = 4.184


def iqr_outliers(x, k=1.5):
    """A boolean Series with the index of x: True where x is below Q1 - k IQR or above Q3 + k IQR (missing values:
    False)."""
    # TODO 17.1: Tukey's fences
    raise NotImplementedError("TODO 17.1")


def robust_z(x):
    """(x - median) / (1.4826 MAD), MAD the median absolute deviation from the median: for normal data about the
    usual z score, but not pulled about by outliers."""
    # TODO 17.2: A z score that outliers cannot move
    raise NotImplementedError("TODO 17.2")


def energy_shares(p):
    """A DataFrame with the index of p and columns fat, carbohydrates, protein: the share of each in the energy
    computed from the three (9, 4 and 4 kcal per g); missing where that energy is 0."""
    # TODO 17.3: Where does the energy come from?
    raise NotImplementedError("TODO 17.3")


def kj_typed_as_kcal(p, tol=0.1):
    """A Series with the index of p, of text: "kJ in kcal" where energy_kcal is within tol (10%) of 4.184 times
    the energy computed from fat, carbohydrates and protein; "kcal / 4.184" where it is within tol of that energy
    divided by 4.184; missing elsewhere, and where the computed energy is below 20 kcal (there the test means
    little)."""
    # TODO 17.4: A suspicion, put to the test
    raise NotImplementedError("TODO 17.4")


def composition_plot(p, groups, colours):
    """A Figure with one Axes: for each food group of groups, its products as points (share of energy from
    carbohydrates on x, from fat on y; s=6, alpha 0.4) in its colour of colours; the line x + y = 1 (no protein);
    both axes from 0 to 1, equal scales; a legend."""
    # TODO 17.5: The make-up of each food, as a point
    raise NotImplementedError("TODO 17.5")
