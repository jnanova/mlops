r"""E7b. A fault in the instrument: the word pattern \w+ breaks Hindi words into pieces.

In Python, \w does not match the vowel signs of Devanagari, so the word models of E7
saw broken words. This program repeats the runs with a pattern that ends a word at a
space or a punctuation mark. Needs massive_hi.jsonl (see e7_datasets.py):

    python3 experiments/e7_hindi.py FOLDER
"""
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from e7_datasets import GRID, SEEDS, load
from rmlab import RESULTS, names

PATTERNS = {"broken": r"\w+", "whole": r"[^\s.,?!।]+"}
SAMPLE = "मुझे शुक्रवार को जगा दो"             # wake me up on Friday


def run(method, words, seed, folder):
    change = {} if method == "char" else dict(token_pattern=PATTERNS[words])
    return names.one_run(method, load("scenario_hi", folder), seed, grid=GRID, **change)


if __name__ == "__main__":
    for words, pattern in PATTERNS.items():
        print(words, re.findall(pattern, SAMPLE))
    pairs = [(m, w) for m in ("word", "word12") for w in PATTERNS] + [("char", "-")]
    jobs = [(m, w, s, sys.argv[1]) for m, w in pairs for s in range(SEEDS)]
    d = pd.DataFrame(jobs, columns=["method", "words", "seed", "folder"])
    d["accuracy"] = names.many(run, jobs)
    d = d.drop(columns="folder").round(5)
    d.to_csv(RESULTS / "e7_hindi.csv", index=False)
    print(d.groupby(["method", "words"], sort=False).accuracy.mean().round(3)
          .to_string())
