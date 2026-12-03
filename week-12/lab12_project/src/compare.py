"""Lab 2: show the results of all models in one table, best ROC AUC first."""
from pathlib import Path

import pandas as pd

RESULTS_FILES = [Path("reports/zoo_results.csv"), Path("reports/pytorch_results.csv")]


def main():
    results = pd.concat([pd.read_csv(f, index_col="model") for f in RESULTS_FILES])
    results = results.sort_values("roc_auc", ascending=False)
    print(results.to_string())


if __name__ == "__main__":
    main()
