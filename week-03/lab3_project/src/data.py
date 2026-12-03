"""Load the credit card default data and split it into training and test sets."""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

DATA_FILE = Path("data/raw/default of credit card clients.xls")
TARGET = "default"
SEED = 42
TEST_SIZE = 0.2


def load_data(path=DATA_FILE):
    """Read the data file and return a table whose target column is named 'default'."""
    df = pd.read_excel(path, header=1)
    df = df.rename(columns={"default payment next month": TARGET})
    return df


def split_data(df, test_size=TEST_SIZE, seed=SEED):
    """Return X_train, X_test, y_train, y_test (by default 80% / 20%; same default rate in both)."""
    features = [c for c in df.columns if c not in ("ID", TARGET)]
    X = df[features]
    y = df[TARGET]
    return train_test_split(X, y, test_size=test_size, stratify=y, random_state=seed)


if __name__ == "__main__":
    X_train, X_test, y_train, y_test = split_data(load_data())
    print(f"Training set: {len(X_train)} rows, default rate {y_train.mean():.4f}")
    print(f"Test set:     {len(X_test)} rows, default rate {y_test.mean():.4f}")
    print(f"Input columns: {X_train.shape[1]}")
    print(list(X_train.columns))
