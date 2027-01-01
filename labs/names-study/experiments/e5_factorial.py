"""E5. A factorial experiment: features x number of training names x typing errors.

Every combination of the three factors is run with the same 10 seeds, C = 1.
Writes results/e5_factorial.csv.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import RESULTS, names

METHODS, SIZES, RATES = ("word12", "char"), (100, 400, 1600), (0.0, 0.05, 0.1, 0.2)


def run(method, size, rate, seed):
    data = names.load()
    tr, va, te = names.split(len(data), seed)
    train, test = data.iloc[tr[:size]], data.iloc[te]
    model = names.make(method).fit(train.name, train.group)
    return names.accuracy(model, names.typos(test.name, seed, rate), test.group)


if __name__ == "__main__":
    jobs = [(m, n, r, s) for m in METHODS for n in SIZES for r in RATES
            for s in range(10)]
    d = pd.DataFrame(jobs, columns=["features", "size", "rate", "seed"])
    d["accuracy"] = names.many(run, jobs)
    d.round(5).to_csv(RESULTS / "e5_factorial.csv", index=False)
    print(d.pivot_table(index=["features", "size"], columns="rate", values="accuracy")
          .round(3).to_string())
