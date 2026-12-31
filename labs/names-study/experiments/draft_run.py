"""The run behind the DRAFT of the sample paper. It shows how not to do it.

The rows are split at random (the same name can be on both sides), the word model keeps
the setting of the library, and the character model gets the best of 12 settings on the
TEST set. One seed. Compare with e4_runs.py and confirm.py.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import names

SEED = 3

if __name__ == "__main__":
    rows = names.load(unique=False)
    order = np.random.default_rng(SEED).permutation(len(rows))
    cut = round(0.2 * len(rows))
    train, test = rows.iloc[order[cut:]], rows.iloc[order[:cut]]

    def score(method, C=1.0, **changes):
        model = names.make(method, C, **changes).fit(train.name, train.group)
        return names.accuracy(model, test.name, test.group)

    word = score("word")
    tried = {(n, C): score("char", C, ngram_range=n)
             for n in ((2, 4), (2, 5), (3, 5)) for C in (0.3, 1.0, 3.0, 10.0)}
    best = max(tried, key=tried.get)
    print(f"{len(train)} training rows, {len(test)} test rows")
    print(f"majority {score('majority'):.6f}  nb {score('nb'):.6f}  word {word:.6f}")
    for (n, C), a in tried.items():
        mark = "<" if (n, C) == best else ""
        print(f"char n = {n[0]}-{n[1]}, C = {C:4}: {a:.6f} {mark}")
    print(f"reported gain: {100 * (tried[best] - word):.2f} points")
