"""E7. The four methods on twelve data sets: the names of this course and eleven others.

The eleven public sets are not part of this folder. The table below gives the repository
on huggingface.co, the commit and the file; put the files into one folder and run

    python3 experiments/e7_datasets.py FOLDER

Of each set, 3,000 different texts are drawn (all, if there are fewer); then the
protocol of names.one_run is used with 5 seeds. Writes results/e7_datasets.csv.
"""
import csv
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import RESULTS, names
from rmlab.litsearch import simple

# name: (repository, first digits of the commit, file saved as, text field, class field)
SETS = {
    "questions": ("SetFit/TREC-QC", "0a34640b3c", "trec_train.label", None, None),
    "subjectivity": ("SetFit/subj", "f3c1162e67", "subj.jsonl", "text", "label_text"),
    "films": ("SetFit/sst5", "e51bdcd8cd", "sst5.jsonl", "text", "label_text"),
    "reviews": ("SetFit/CR", "01e427e689", "cr.jsonl", "text", "label_text"),
    "news": ("SetFit/bbc-news", "9c31f7087a", "bbc.jsonl", "text", "label_text"),
    "spam": ("codesignal/sms-spam-collection", "93ffab6fa4", "sms.csv", "message",
             "label"),
    "banking": ("mteb/banking77", "18072d2685", "banking.jsonl", "text", "label_text"),
    "assistant": ("mteb/mtop_domain", "b8451f34e2", "mtop_en.jsonl", "text",
                  "label_text"),
    "scenario": ("SetFit/amazon_massive_scenario_en-US", "ca5650004c",
                 "massive_en.jsonl", "text", "label_text"),
    "tweets": ("SetFit/tweet_sentiment_extraction", "0d5359cfbb", "tweet.csv", "text",
               "sentiment"),
    "finance": ("zeroshot/twitter-financial-news-sentiment", "ccbe24de38", "fin.csv",
                "text", "label"),
}
HINDI = {"scenario_hi": ("SetFit/amazon_massive_scenario_hi-IN", "ab63cb8d30",
                         "massive_hi.jsonl", "text", "label_text")}
METHODS, GRID = ("nb", "word", "word12", "char"), (0.1, 1.0, 10.0)
SEEDS, LIMIT = 5, 3000


def load(name, folder):
    """The texts and classes of one set, every text once, at most LIMIT of them."""
    if name == "names":
        return names.load()
    _, _, file, text, group = {**SETS, **HINDI}[name]
    path = Path(folder) / file
    with open(path, encoding="latin-1" if group is None else "utf-8", newline="") as f:
        if group is None:                        # "DESC:manner How did serfdom ..."
            rows = [(line.split(" ", 1)[1].strip(), line.split(":")[0])
                    for line in f]
        else:
            read = csv.DictReader(f) if file.endswith("csv") else map(json.loads, f)
            rows = [(r[text], str(r[group])) for r in read]
    d = pd.DataFrame(rows, columns=["name", "group"])
    d = d[d.name.str.strip() != ""]
    d = d[~d.name.map(simple).duplicated()]
    return d.sample(min(LIMIT, len(d)), random_state=702).reset_index(drop=True)


def run(name, method, seed, folder):
    return names.one_run(method, load(name, folder), seed, grid=GRID)


if __name__ == "__main__":
    folder = sys.argv[1]
    which = sys.argv[2:] or ["names", *SETS, *HINDI]
    jobs = [(n, m, s, folder) for n in which for m in METHODS for s in range(SEEDS)]
    d = pd.DataFrame(jobs, columns=["data", "method", "seed", "folder"])
    d["accuracy"] = names.many(run, jobs)
    d = d.drop(columns="folder").round(5)
    d.to_csv(RESULTS / "e7_datasets.csv", index=False)
    print(d.pivot_table(index="data", columns="method", values="accuracy", sort=False)
          [list(METHODS)].round(3).to_string())
