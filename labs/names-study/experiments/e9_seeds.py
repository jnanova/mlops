"""E9. Where does the variation between runs come from? A small neural network.

Three things are random: the start values of the weights, the order of the training
names, and the split into training and test names. Each is varied alone for 30 seeds
while the others keep the seed 0; then all three together. Writes results/e9_seeds.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import RESULTS, names
from rmlab.net import Net


def run(varied, seed):
    start, order, split = [seed if varied in (v, "all three") else 0
                           for v in ("start values", "order", "split")]
    data = names.load()
    tr, va, te = names.split(len(data), split)
    tr = np.r_[tr, va]
    model = Net(init_seed=start, order_seed=order)
    model.fit(data.name.iloc[tr], data.group.iloc[tr])
    return names.accuracy(model, data.name.iloc[te], data.group.iloc[te])


if __name__ == "__main__":
    jobs = [(v, s) for v in ("start values", "order", "split", "all three")
            for s in range(30)]
    d = pd.DataFrame(jobs, columns=["varied", "seed"])
    d["accuracy"] = names.many(run, jobs)
    d.round(5).to_csv(RESULTS / "e9_seeds.csv", index=False)
    print(d.groupby("varied", sort=False).accuracy
          .agg(["mean", "std", "min", "max"]).round(4).to_string())
