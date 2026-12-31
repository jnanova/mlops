"""E6. An ablation: take one part at a time out of the character pipeline.

Every row is run with the same 10 seeds and C = 1. Writes results/e6_ablation.csv.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import RESULTS, names, stats

PARTS = {"full pipeline": {},
         "no weighting of rare n-grams (idf)": dict(use_idf=False),
         "capital letters kept": dict(lowercase=False),
         "n-grams run over the spaces": dict(analyzer="char"),
         "only n = 2 and 3": dict(ngram_range=(2, 3)),
         "only n = 5": dict(ngram_range=(5, 5)),
         "only n = 2": dict(ngram_range=(2, 2))}


def run(part, seed, rate):
    return names.one_run("char", names.load(), seed, rate, grid=(1.0,), **PARTS[part])


if __name__ == "__main__":
    jobs = [(p, s, r) for p in PARTS for s in range(10) for r in (0.0, 0.1)]
    d = pd.DataFrame(jobs, columns=["pipeline", "seed", "rate"])
    d["accuracy"] = names.many(run, jobs)
    d.round(5).to_csv(RESULTS / "e6_ablation.csv", index=False)
    n = len(names.load())
    for rate in (0.0, 0.1):
        t = d[d.rate == rate].pivot(index="seed", columns="pipeline", values="accuracy")
        full = t["full pipeline"]
        print(f"Typing errors {rate:.0%}: full pipeline {full.mean():.3f}")
        for p in list(PARTS)[1:]:
            m, lo, hi = stats.corrected_interval(t[p] - full, 0.8 * n, 0.2 * n)
            print(f"  {p:36} {100 * m:+6.2f} [{100 * lo:6.2f}, {100 * hi:5.2f}]")
