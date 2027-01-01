"""Images as arrays: 0 is the paper, 16 is the darkest ink."""
import numpy as np


def read_digits(path):
    """Reads the images of handwritten digits: an array (images, 8, 8) of whole numbers, and the array of the digits.
    A line of the file holds the 64 grey values of one image, row by row, and then the digit."""
    # TODO 26.1: np.loadtxt with delimiter="," and dtype=int; then slices and reshape
    raise NotImplementedError("TODO 26.1")


def show(image):
    """Prints an image with characters, two for each pixel."""
    for row in image:
        print("".join(" .:-=+*#@"[min(int(v) // 2, 8)] * 2 for v in row).rstrip())


def negative(image):
    """Ink and paper exchanged: 0 becomes 16, 16 becomes 0."""
    # TODO 26.2: 16 minus every value
    raise NotImplementedError("TODO 26.2")


def mirror(image):
    """Left and right exchanged."""
    # TODO 26.3: A slice that takes the columns backwards
    raise NotImplementedError("TODO 26.3")


def add_ink(image, amount):
    """Every value raised by amount (lowered, if amount is negative), but kept between 0 and 16."""
    # TODO 26.4: An addition, and np.clip
    raise NotImplementedError("TODO 26.4")


def mean_images(images, digits):
    """The mean image of each digit: an array (10, 8, 8)."""
    # TODO 26.5: For each digit: a mask, the images that it chooses, their mean
    raise NotImplementedError("TODO 26.5")


def nearest_mean(image, means):
    """The digit whose mean image is nearest to the image."""
    # TODO 26.6: The squared distance to each of the ten means, and argmin
    raise NotImplementedError("TODO 26.6")


def nearest_neighbours(image, images, digits, k=3):
    """The digit that is most frequent among the k known images nearest to the image (the smallest one, if there
    are several)."""
    # TODO 26.7: The squared distances, the first k places of argsort, the votes with np.bincount
    raise NotImplementedError("TODO 26.7")


def confusion(true, predicted):
    """An array (10, 10): row a, column b holds how many images of the digit a were called b."""
    # TODO 26.8: Start with zeros, and count the pairs
    raise NotImplementedError("TODO 26.8")
