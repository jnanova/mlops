"""Reading and writing text files."""
import re
from pathlib import Path


def read_lines(path):
    """The lines of a text file as a list of strings, without the sign for the end of the line."""
    # TODO 19.1: Open the file with with; go through its lines; cut the "\n" off with rstrip
    raise NotImplementedError("TODO 19.1")


def read_verses(path):
    """A dictionary number: verse, from a file with lines that hold a number, a tab and a verse."""
    # TODO 19.2: Use read_lines, and split each line at the tab, "\t"
    raise NotImplementedError("TODO 19.2")


def find_verses(verses, word):
    """The sorted numbers of the verses that have word as a whole word; capital and small letters are the same."""
    # TODO 19.3: The words of a verse are re.findall(r"[a-z']+", verse.lower())
    raise NotImplementedError("TODO 19.3")


def write_report(path, verses, numbers):
    """Writes the verses with the given numbers to a new file, one on each line, such as "13. Listen, my heart ..."."""
    # TODO 19.4: Open the file with the mode "w"; write each line with its "\n"
    raise NotImplementedError("TODO 19.4")


def read_log(path):
    """The log of a training run as a list of dictionaries, one for each epoch, with the keys epoch (int), loss,
    accuracy and test_accuracy (float). Lines that start with # are comments."""
    # TODO 19.5: The words of a line are, in turn, a name and its value
    raise NotImplementedError("TODO 19.5")


def best_epoch(rows):
    """The epoch with the highest test_accuracy; the first one if several have it."""
    # TODO 19.6: Use max with a key
    raise NotImplementedError("TODO 19.6")


def text_files(folder):
    """A list of tuples (name, number of lines) for all the .txt files directly in a folder, sorted by name."""
    # TODO 19.7: Path(folder).glob("*.txt") gives the paths; a path has a name
    raise NotImplementedError("TODO 19.7")
