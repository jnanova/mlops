"""The canteen's first script after the refactoring of Lecture 26.

It prints exactly what legacy/canteen_check.py prints, faults included: a refactoring
changes how the code is written, not what it does. The comparison with
legacy/expected_output.txt (tests/test_legacy.py records it) shows that it does.

    python3 legacy/canteen_check_refactored.py [FILE]
"""

import csv
import sys
from collections import Counter

# The limits of the first script, in one place. A value above its limit is high.
FOOD_LIMITS = {"sugars": 22.5, "salt": 1.5, "fat": 17.5, "saturated_fat": 5.0}
DRINK_LIMITS = {"salt": 0.75, "fat": 8.75, "saturated_fat": 2.5}
DRINK_SUGARS_LIMIT = 11.25  # a drink above this is refused, whatever else it holds
VERDICT_BY_HIGHS = {0: "OK", 1: "LIMIT"}  # two or more high nutrients: "NO"


def number(row: dict[str, str], column: str) -> float:
    """The value in a column; an empty cell counts as 0, as in the first script."""
    return float(row[column] or 0)


def is_high(kind: str, nutrient: str, value: float, limit: float) -> bool:
    """Whether a value is above its limit. The first script compared the sugars of a
    food with >= and everything else with >: kept, and made visible, until the
    committee decides which is meant."""
    if kind == "food" and nutrient == "sugars":
        return value >= limit
    return value > limit


def verdict(row: dict[str, str]) -> str:
    """'OK', 'LIMIT' or 'NO'; '?' when the kind is not given."""
    kind = row["kind"]
    if kind == "":
        return "?"
    if kind != "food" and number(row, "sugars") > DRINK_SUGARS_LIMIT:
        return "NO"
    limits = FOOD_LIMITS if kind == "food" else DRINK_LIMITS
    highs = sum(is_high(kind, n, number(row, n), lim) for n, lim in limits.items())
    return VERDICT_BY_HIGHS.get(highs, "NO")


def main(path: str = "data/products.csv") -> None:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    counts: Counter[str] = Counter()
    for row in rows:
        v = verdict(row)
        counts[v] += 1
        print(row["code"], row["name"], v)
    print(" ".join(f"{v} {counts[v]}" for v in ("OK", "LIMIT", "NO", "?")))


if __name__ == "__main__":
    main(*sys.argv[1:2])
