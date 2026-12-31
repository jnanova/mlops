"""The confirmatory test on the locked names, exactly as in plan/preregistration.md.

Writes results/confirm.csv (one row per hypothesis) and results/confirm_items.csv.
"""
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import DATA, RESULTS, manifest, names, stats

SEED = 702


def words(name):
    return set(re.findall(r"\w+", name.lower()))


if __name__ == "__main__":
    data, test = names.load("open"), names.load("locked")
    noisy = names.typos(test.name, SEED)
    items = pd.DataFrame({"name": test.name, "with_typos": noisy, "group": test.group})
    known = set().union(*data.name.map(words))
    items["new_word"] = [bool(words(n) - known) for n in test.name]
    for m in ("word12", "char"):
        rest, val, first = names.split(len(data), SEED, test=0.0)
        C, _ = names.tune(m, data.iloc[rest], data.iloc[val])
        model = names.make(m, C).fit(data.name, data.group)
        items[m], items[m + "_typos"] = model.predict(test.name), model.predict(noisy)
        print(f"{m}: C = {C}")
    items.to_csv(RESULTS / "confirm_items.csv", index=False)

    every = pd.Series(True, index=items.index)
    plan = [("H1", "typing errors", "_typos", every), ("H2", "clean names", "", every),
            ("H3", "clean names with a new word", "", items.new_word)]
    rows = []
    for h, what, end, use in plan:
        a, b = [items.loc[use, m + end] == items.group[use] for m in ("char", "word12")]
        d, lo, hi = stats.bootstrap_diff(a, b, seed=SEED)
        only_a, only_b, p = stats.mcnemar(a, b)
        rows.append(dict(hypothesis=h, test=what, names=int(use.sum()), char=a.mean(),
                         word12=b.mean(), difference=d, low=lo, high=hi,
                         only_char=only_a, only_word12=only_b, p=p))
    r = pd.DataFrame(rows)
    r["p_holm"] = stats.holm(r.p)
    r.to_csv(RESULTS / "confirm.csv", index=False)
    manifest.save(RESULTS / "confirm.json", [DATA / "names.csv"], seed=SEED)
    print(r.to_string(index=False, float_format=lambda v: f"{v:.4g}"))
