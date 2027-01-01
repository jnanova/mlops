"""E2. The same methods, tested with and without the same name in training and test.

A shop list holds the same name several times. "rows": the rows are split at random, so
that a name can be on both sides. "names": all rows of one name stay together.
Writes results/e2_leak.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import RESULTS, names


def run(method, how, seed):
    rows = names.load(unique=False)
    rng = np.random.default_rng(seed)
    if how == "rows":
        in_test = rng.random(len(rows)) < 0.2
    else:
        keys = rows.key.unique()
        in_test = rows.key.isin(keys[rng.random(len(keys)) < 0.2]).to_numpy()
    train, test = rows[~in_test], rows[in_test]
    model = names.make(method).fit(train.name, train.group)
    right = model.predict(test.name) == test.group
    seen = test.key.isin(set(train.key))
    return dict(method=method, split=how, seed=seed, accuracy=right.mean(),
                share_seen=seen.mean(), accuracy_seen=right[seen].mean(),
                accuracy_new=right[~seen].mean())


if __name__ == "__main__":
    jobs = [(m, how, s) for m in ("word", "word12", "char") for how in ("rows", "names")
            for s in range(20)]
    d = pd.DataFrame(names.many(run, jobs)).round(5)
    d.to_csv(RESULTS / "e2_leak.csv", index=False)
    print(d.groupby(["split", "method"]).mean(numeric_only=True).drop(columns="seed")
          .round(3).to_string())
