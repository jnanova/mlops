"""All-pairs test sets: a small set of test cases in which every value of every factor
appears together with every value of every other factor at least once (Lecture 30).

    python3 tools/pairwise.py

The method is greedy: start from every pair still to cover; repeatedly pick, among all
full combinations, one that covers the most uncovered pairs (the first such in a fixed
order, so the result is the same every time). It is not the smallest possible set, but
it is small, and the program is short enough to read.
"""

from __future__ import annotations

from itertools import combinations, product


def pairs_of(case: tuple[str, ...]) -> set[tuple[int, str, int, str]]:
    return {(i, case[i], j, case[j]) for i, j in combinations(range(len(case)), 2)}


def all_pairs(factors: dict[str, list[str]]) -> list[tuple[str, ...]]:
    values = list(factors.values())
    todo = set()
    for i, j in combinations(range(len(values)), 2):
        todo |= {(i, a, j, b) for a in values[i] for b in values[j]}
    cases = []
    while todo:
        best = max(product(*values), key=lambda c: len(pairs_of(c) & todo))
        cases.append(best)
        todo -= pairs_of(best)
    return cases


FACTORS = {
    "kind": ["food", "drink", "unknown"],
    "sugars": ["low", "medium", "high"],
    "salt": ["low", "medium", "high"],
    "serving": ["none", "small", "large"],
    "policy": ["v1", "v2"],
}

if __name__ == "__main__":
    cases = all_pairs(FACTORS)
    full = 1
    for v in FACTORS.values():
        full *= len(v)
    print(f"all combinations: {full}; all pairs covered by {len(cases)} cases")
    print("  ".join(f"{k:<8}" for k in FACTORS))
    for c in cases:
        print("  ".join(f"{v:<8}" for v in c))
