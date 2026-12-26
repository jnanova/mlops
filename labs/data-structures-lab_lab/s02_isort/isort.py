"""isort.py: insertion sort with counts (Session 2), the same algorithm as isort.c."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from rng import Rng  # noqa: E402


def isort(a):
    """Sorts the list a in place; returns (comparisons, moves)."""
    comparisons = moves = 0
    # TODO 2.4: The same loops as in C, counting comparisons and moves
    return comparisons, moves


def make_input(n, kind, seed=0):
    """A list of n ints: kind 's' sorted, 'r' reversed, 'x' random in 0 .. 999999 (the same numbers as in C)."""
    if kind == "s":
        return list(range(n))
    if kind == "r":
        return list(range(n - 1, -1, -1))
    r = Rng(seed)
    return [r.below(1000000) for _ in range(n)]
