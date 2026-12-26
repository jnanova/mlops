"""Write the allowed range of each model input, taken from the training data, to input_schema.json.

Usage (from the project folder):  python src/make_schema.py
"""
import json

import pandas as pd
import yaml

from data import load_data, split_data

with open("config.yaml") as f:
    config = yaml.safe_load(f)

# The same training data as train.py: the same split, without the excluded columns.
df = load_data(config["data"]["path"])
X_train, X_test, y_train, y_test = split_data(
    df, test_size=config["split"]["test_size"], seed=config["split"]["seed"])
X_train = X_train.drop(columns=config["exclude_columns"])

schema = {}
for name in X_train.columns:
    if not pd.api.types.is_integer_dtype(X_train[name]):
        raise ValueError(f"{name} does not contain whole numbers; this script expects whole numbers only")
    schema[name] = {"min": int(X_train[name].min()), "max": int(X_train[name].max())}

with open("input_schema.json", "w") as f:
    json.dump(schema, f, indent=2)
    f.write("\n")

print(f"Wrote input_schema.json: {len(schema)} inputs, ranges from {len(X_train)} training rows.")
for name, allowed in schema.items():
    print(f"  {name:10s} {allowed['min']:>8d} to {allowed['max']:>8d}")
