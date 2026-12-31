"""Flashcards in the terminal. Run:  python3 flashcards.py --help"""
import argparse
import random

from quiz import check_answer, choose
from store import load_cards, save_cards


def read_arguments():
    """The arguments of the command line: file (default elements.json), --number (default 5) and --seed (default none)."""
    # TODO 21.6: Make a parser, add the three arguments, return parser.parse_args()
    raise NotImplementedError("TODO 21.6")


def main():
    """Asks the questions, says after each answer whether it was right, and saves the counts."""
    args = read_arguments()
    # TODO 21.7: Load the cards; ask args.number of them with choose and check_answer; print the result; save the cards
    raise NotImplementedError("TODO 21.7")


if __name__ == "__main__":
    main()
