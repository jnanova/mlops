"""E3. How much does the tuning budget decide? Random search over the settings.

For each method, 60 settings are drawn at random. Each is judged on the validation names
and, for this lesson only, also on the test names. Writes results/e3_tuning.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import RESULTS, names, stats

SEED, TRIALS = 702, 60


def draw(method, rng):
    """One random setting: the range of n, the strength C and two switches."""
    if method == "word":
        lo, hi = 1, int(rng.integers(1, 4))
    else:
        lo = int(rng.integers(1, 4))
        hi = lo + int(rng.integers(0, 5))
    return dict(C=float(10 ** rng.uniform(-2, 1)), ngram_range=(lo, hi),
                sublinear_tf=bool(rng.integers(2)), min_df=int(rng.integers(1, 6)))


def run(method, trial, setting):
    data = names.load()
    tr, va, te = names.split(len(data), SEED)
    model = names.make(method, **setting).fit(data.name.iloc[tr], data.group.iloc[tr])
    val, test = [names.accuracy(model, data.name.iloc[i], data.group.iloc[i])
                 for i in (va, te)]
    lo, hi = setting["ngram_range"]
    return dict(method=method, trial=trial, C=round(setting["C"], 5), n_min=lo,
                n_max=hi, sublinear=setting["sublinear_tf"],
                min_df=setting["min_df"], val=val, test=test)


if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
    jobs = [(m, i, draw(m, rng)) for m in ("word", "char") for i in range(TRIALS)]
    d = pd.DataFrame(names.many(run, jobs)).round(5)
    d.to_csv(RESULTS / "e3_tuning.csv", index=False)
    print("Expected best validation accuracy after k random settings")
    print(f"{'k':>3} {'word':>7} {'char':>7}")
    for k in (1, 2, 5, 10, 20, 40, 60):
        print(f"{k:3}", *(f"{stats.best_of(d[d.method == m].val, k):7.3f}"
                          for m in ("word", "char")))
    for m, g in d.groupby("method"):
        best = g.loc[g.val.idxmax()]
        print(f"{m}: best by validation: val {best.val:.3f}, test {best.test:.3f}; "
              f"best by test: {g.test.max():.3f}; median test {g.test.median():.3f}")
