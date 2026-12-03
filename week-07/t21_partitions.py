"""T21 demonstration: batch scoring by partitions.

The 6,000 test customers are split into 4 partitions (4 files). Each partition is scored by a
separate process, as a separate machine would do it, and the results are put together again.
They are compared with the results of scoring all 6,000 customers in one call.
Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
"""
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split

FOLDER = Path("t21_partitions")


def score_partition(i):
    """What one machine does: read the model and its own partition, score it, write the results."""
    model = joblib.load(FOLDER / "model.joblib")
    customers = pd.read_csv(FOLDER / f"customers_part{i}.csv")
    p = model.predict_proba(customers)[:, 1]
    pd.DataFrame({"probability_of_default": p}).to_csv(FOLDER / f"scores_part{i}.csv", index=False)
    return len(customers)


def main():
    df = pd.read_excel("default of credit card clients.xls", header=1)
    df = df.rename(columns={"default payment next month": "default"})
    X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
    y = df["default"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42)

    # The champion's settings (Lab 3), trained once and saved, as a deployment receives it.
    model = HistGradientBoostingClassifier(
        learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42).fit(X_train, y_train)
    FOLDER.mkdir(exist_ok=True)
    joblib.dump(model, FOLDER / "model.joblib")

    # 1. One batch: all 6,000 test customers in one call.
    p_one_batch = model.predict_proba(X_test)[:, 1]

    # 2. Four partitions of the rows, each written to its own file.
    for i, rows in enumerate(np.array_split(np.arange(len(X_test)), 4)):
        X_test.iloc[rows].to_csv(FOLDER / f"customers_part{i}.csv", index=False)
        print(f"partition {i}: test customers {rows[0]} to {rows[-1]}, file customers_part{i}.csv")

    # Four separate processes; "spawn" starts each one as a new Python program.
    with ProcessPoolExecutor(max_workers=4, mp_context=multiprocessing.get_context("spawn")) as pool:
        counts = list(pool.map(score_partition, range(4)))
    print(f"customers scored by each of the 4 processes: {counts}")

    # 3. Put the four results together again, in the same order, and compare.
    # float_precision="round_trip": read each number back exactly as it was written.
    p_partitions = np.concatenate(
        [pd.read_csv(FOLDER / f"scores_part{i}.csv", float_precision="round_trip")
         ["probability_of_default"].to_numpy() for i in range(4)])
    print(f"customers scored: one batch {len(p_one_batch):,}, four partitions {len(p_partitions):,}")
    print(f"identical probabilities for every customer: {np.array_equal(p_one_batch, p_partitions)}")


if __name__ == "__main__":
    main()
