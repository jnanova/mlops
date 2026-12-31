"""Prints a report on a reading diary. Example:  python3 main.py data"""
import argparse
from pathlib import Path

import diary


def main():
    """Reads the folder from the command line and prints the report."""
    parser = argparse.ArgumentParser(description="A report on a reading diary.")
    parser.add_argument("folder", type=Path, help="the folder with diary.csv and books.csv")
    folder = parser.parse_args().folder
    evenings = diary.read_diary(folder / "diary.csv")
    books = diary.read_books(folder / "books.csv")
    total = sum(e.pages for e in evenings)
    print(f"{total} pages on {len(evenings)} evenings, {total / len(evenings):.1f} pages an evening")
    for month, pages in diary.pages_by_month(evenings).items():
        print(f"{month} {pages:5} {'*' * (pages // 10)}")
    for book, pages in diary.pages_left(evenings, books).items():
        print(f"{book}: {pages} pages left, about {diary.evenings_needed(pages, evenings)} evenings")


if __name__ == "__main__":
    main()
