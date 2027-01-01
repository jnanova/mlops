"""Makes data/ratings.csv: INVENTED ratings for the lesson on studies with people.

40 questions, two systems (A and B), 5 raters; every rater scores both answers to every
question from 1 (useless) to 5 (very good). The scores are simulated: questions differ
in difficulty, raters in strictness, and the answer shown first gets a small bonus.
System B is truly better by 0.2 points on average.
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import DATA

QUESTIONS, RATERS, SEED = 40, 5, 702


def simulate(rng, better=0.2, questions=QUESTIONS, raters=RATERS):
    """Rows (question, rater, system, shown, score)."""
    hard = rng.normal(0, 0.7, questions)
    strict = rng.normal(0, 0.4, raters)
    special = rng.normal(0, 0.5, (questions, 2))    # one system suits a question more
    rows = []
    for q in range(questions):
        for r in range(raters):
            first = (q + r) % 2             # counterbalanced: A first in one half of
            for s in range(2):              # the cases, B first in the other half
                x = (3.2 + hard[q] - strict[r] + special[q, s] + better * s
                     + 0.2 * (s == first) + rng.normal(0, 0.6))
                rows.append((q + 1, r + 1, "AB"[s], "first" if s == first else "second",
                             int(np.clip(round(x), 1, 5))))
    return rows


if __name__ == "__main__":
    with open(DATA / "ratings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["question", "rater", "system", "shown", "score"])
        w.writerows(simulate(np.random.default_rng(SEED)))
