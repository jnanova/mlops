"""Keeps flashcards in a JSON file. A card is a dictionary with the keys front, back, asked and right."""
import json


def load_cards(path):
    """The list of cards in the file; an empty list if the file does not exist."""
    # TODO 21.1: json.load(f) reads the whole list; catch the FileNotFoundError
    raise NotImplementedError("TODO 21.1")


def save_cards(path, cards):
    """Writes the list of cards to the file, readable for people: indented, and with all letters as they are."""
    # TODO 21.2: json.dump with ensure_ascii=False and indent=2
    raise NotImplementedError("TODO 21.2")
