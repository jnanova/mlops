"""Sugars in one portion of a product: a first version, with faults that a type checker
finds before the program runs (Lecture 23). Check it with

    mypy exercises/portion.py
"""

from snackcheck.model import Product


def sugars_per_portion(p: Product) -> float:
    """Grams of sugars in one portion of p."""
    return p.nutrients.sugars * p.serving / 100
