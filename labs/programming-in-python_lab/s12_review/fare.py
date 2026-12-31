"""The fare of a taxi. This file is right; step 12.3 asks for its tests."""


def fare(km):
    """The fare in rupees for a ride of km kilometres: 30 rupees for the first 2 km or less, and 16 rupees for
    each further kilometre or part of one. A ride of 0 km costs nothing. A distance below 0 gives a ValueError."""
    if km < 0:
        raise ValueError(f"a ride of {km} km")
    if km == 0:
        return 0
    if km <= 2:
        return 30
    further = km - 2
    whole = int(further)
    if whole < further:
        whole = whole + 1
    return 30 + 16 * whole
