"""The diary: reads the files and computes; it neither asks nor prints."""
import csv
from dataclasses import dataclass


@dataclass
class Evening:
    """One evening of reading."""
    date: str
    book: str
    pages: int


def read_diary(path):
    """The evenings of a CSV file with the columns date, book, pages. A line with 0 or fewer pages gives a ValueError."""
    evenings = []
    with open(path, encoding="utf-8", newline="") as f:
        for number, row in enumerate(csv.DictReader(f), start=2):
            pages = int(row["pages"])
            if pages <= 0:
                raise ValueError(f"{path}, line {number}: {pages} pages")
            evenings.append(Evening(row["date"], row["book"], pages))
    return evenings


def read_books(path):
    """A dictionary book: number of pages."""
    with open(path, encoding="utf-8", newline="") as f:
        return {row["book"]: int(row["pages"]) for row in csv.DictReader(f)}


def pages_by_month(evenings):
    """A dictionary month (such as "2026-01"): pages read in it."""
    total = {}
    for e in evenings:
        total[e.date[:7]] = total.get(e.date[:7], 0) + e.pages
    return total


def pages_left(evenings, books):
    """A dictionary book: pages still to read, for every book that is not finished."""
    left = dict(books)
    for e in evenings:
        left[e.book] = left[e.book] - e.pages
    return {book: pages for book, pages in left.items() if pages > 0}


def evenings_needed(pages, evenings):
    """How many more evenings the pages take at the mean speed of the diary, rounded up."""
    mean = sum(e.pages for e in evenings) / len(evenings)
    return int(-(-pages // mean))
