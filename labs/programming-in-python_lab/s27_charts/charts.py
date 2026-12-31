"""Charts with Matplotlib. Every function returns the figure that it has drawn; make_charts.py saves them."""
import matplotlib.pyplot as plt
import numpy as np


def temperature_chart(months, series):
    """One line for each city. series is a dictionary: the name of the city, and its values, one for each month."""
    fig, ax = plt.subplots(figsize=(6, 3.4), layout="constrained")
    # TODO 27.1: A line with a label for each city; the names of the axes; a legend
    return fig


def word_chart(words, counts):
    """A horizontal bar for each word; the first word at the top."""
    fig, ax = plt.subplots(figsize=(6, 3.4), layout="constrained")
    # TODO 27.2: ax.barh, the first word at the top, the name of the x axis
    return fig


def dice_sums(n, rng):
    """The sums of n throws of two dice, as an array."""
    # TODO 27.3: A table of random whole numbers from 1 to 6 with n rows and 2 columns; its sums along the rows
    raise NotImplementedError("TODO 27.3")


def dice_chart(sums):
    """The share of each sum from 2 to 12, as a histogram, and the exact probabilities as points."""
    fig, ax = plt.subplots(figsize=(6, 3.4), layout="constrained")
    # TODO 27.4: A histogram with one bar for each sum, in shares; the points; names and legend
    return fig


def flower_chart(length, width, species):
    """A point for each flower; each species has its own colour and marker. The three arguments are arrays."""
    fig, ax = plt.subplots(figsize=(6, 3.4), layout="constrained")
    # TODO 27.5: For each species a mask and a scatter; names and legend
    return fig


def random_walk(steps, rng):
    """The places of a walker who starts at 0 and goes one step up or down at random: an array of steps + 1 numbers."""
    # TODO 27.6: rng.choice for the steps, np.cumsum for the places, and the 0 in front
    raise NotImplementedError("TODO 27.6")


def typical_distance(steps, walks, rng):
    """The root of the mean of the squared last places of many walks."""
    # TODO 27.7: The last place of each walk, squared; the mean; the square root
    raise NotImplementedError("TODO 27.7")


def walk_chart(places):
    """A line for each walk of the list places, and the curves plus and minus the square root of the steps."""
    fig, ax = plt.subplots(figsize=(6, 3.4), layout="constrained")
    for p in places:
        ax.plot(p, linewidth=1)
    n = np.arange(len(places[0]))
    ax.plot(n, np.sqrt(n), "k--", label="square root of the steps")
    ax.plot(n, -np.sqrt(n), "k--")
    ax.set_xlabel("steps")
    ax.set_ylabel("place")
    ax.legend()
    return fig
