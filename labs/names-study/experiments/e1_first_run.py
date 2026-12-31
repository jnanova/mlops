"""E1. One run of four methods with the settings of the library, as a first look.

Writes results/e1_items.csv: for every test name, what each method answered on the clean
name and on a copy with typing errors. Lectures 7, 13 and 14 use these answers.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import RESULTS, names

SEED = 702
METHODS = ("majority", "nb", "word", "word12", "char")

if __name__ == "__main__":
    data = names.load()
    train, val, test = names.split(len(data), SEED)
    train = data.iloc[train.tolist() + val.tolist()]
    test = data.iloc[test]
    noisy = names.typos(test.name, SEED)
    items = pd.DataFrame({"name": test.name, "with_typos": noisy, "group": test.group})
    print(f"{len(train)} training names, {len(test)} test names")
    print(f"{'method':10} {'clean':>7} {'typos':>7}")
    for m in METHODS:
        model = names.make(m).fit(train.name, train.group)
        items[m], items[m + "_typos"] = model.predict(test.name), model.predict(noisy)
        clean, typo = [(items[c] == items.group).mean() for c in (m, m + "_typos")]
        print(f"{m:10} {clean:7.3f} {typo:7.3f}")
    items.to_csv(RESULTS / "e1_items.csv", index=False)
