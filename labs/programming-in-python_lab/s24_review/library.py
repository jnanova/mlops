"""Practice tasks on Units 3 to 5: the loans of a small library."""
import csv


def read_loans(path):
    """The loans of the file as a list of tuples (member, book, days). days is an int, or None where the field is empty
    because the book is still out."""
    # TODO 24.1: csv.DictReader; treat the empty field before int
    raise NotImplementedError("TODO 24.1")


def days_by_member(loans):
    """A dictionary member: the sum of the days of the loans that have come back. A member whose books are all still
    out has 0."""
    # TODO 24.2: One dictionary, one loop with unpacking
    raise NotImplementedError("TODO 24.2")


def late(loans, limit):
    """The loans that were longer than limit days, the longest first; equal ones in the order of the member's name."""
    # TODO 24.3: A comprehension with a condition, and sorted with a key
    raise NotImplementedError("TODO 24.3")


class WaitingList:
    """The members who wait for one book, in the order in which they came."""

    # TODO 24.4: Write __init__(self, book), join(self, member), next(self) and __len__(self)
    def __init__(self, book):
        """Keeps the title of the book; at the start nobody waits."""
        raise NotImplementedError("TODO 24.4")
    
    def join(self, member):
        """Puts a member at the end. ValueError if the member is waiting already."""
        raise NotImplementedError("TODO 24.4")
    
    def next(self):
        """Takes the first member off and returns the name; None if nobody waits."""
        raise NotImplementedError("TODO 24.4")
    
    def __len__(self):
        """How many members wait: len(w)."""
        raise NotImplementedError("TODO 24.4")
