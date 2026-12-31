"""E4. The main comparison: 30 paired runs of the protocol of names.one_run.

In run s all methods get the same split and the same typing errors.
Writes results/e4_runs.csv.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import DATA, RESULTS, manifest, names, stats

METHODS, RUNS, RATES = ("nb", "word", "word12", "char"), 30, (0.0, 0.1)


def run(method, seed, rate):
    return names.one_run(method, names.load(), seed, rate)


if __name__ == "__main__":
    jobs = [(m, s, r) for m in METHODS for s in range(RUNS) for r in RATES]
    d = pd.DataFrame(jobs, columns=["method", "seed", "rate"])
    d["accuracy"] = names.many(run, jobs)
    d.round(5).to_csv(RESULTS / "e4_runs.csv", index=False)
    manifest.save(RESULTS / "e4_runs.json", [DATA / "names.csv"], methods=METHODS,
                  runs=RUNS, rates=RATES)
    t = d.pivot(index=["rate", "seed"], columns="method", values="accuracy")
    n = len(names.load())
    for rate in RATES:
        r = t.loc[rate]
        print(f"Typing errors {rate:.0%}:", ", ".join(
            f"{m} {r[m].mean():.3f} (SD {r[m].std():.3f})" for m in METHODS))
        for a, b in (("char", "word"), ("char", "word12"), ("word12", "word")):
            m, lo, hi = stats.corrected_interval(r[a] - r[b], 0.8 * n, 0.2 * n)
            print(f"  {a} - {b}: {100 * m:+.2f} points, 95% interval "
                  f"[{100 * lo:.2f}, {100 * hi:.2f}], "
                  f"{(r[a] > r[b]).sum()} of {RUNS} runs")
