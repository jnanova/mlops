# T33 demonstration: one pipeline, copied for several clients. Our 30,000 customers are split at random into four
# "banks" that may not share data. Each bank's data is checked against a common schema; the same pipeline then trains
# a model for each bank on its own data; a retrained model replaces the current one only if it is better.
# Run with the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
import time
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"}).drop(columns=["SEX"])
INPUTS = [c for c in df.columns if c not in ("ID", "default")]           # the champion's 22 inputs
SCHEMA = {c: "int64" for c in ["ID"] + INPUTS + ["default"]}            # the common schema: names and types

rng = np.random.default_rng(42)
bank_of = rng.integers(4, size=len(df))                                  # each customer belongs to one bank
banks = {name: df[bank_of == i].reset_index(drop=True) for i, name in enumerate("ABCD")}
banks["D"] = banks["D"].astype({"AGE": str})                             # bank D sends AGE as text


def schema_problems(data):
    """The differences between a bank's data and the common schema (an empty list: no problem)."""
    problems = [f"missing column {c}" for c in SCHEMA if c not in data.columns]
    problems += [f"extra column {c}" for c in data.columns if c not in SCHEMA]
    problems += [f"{c} is {data[c].dtype}, not {t}" for c, t in SCHEMA.items() if c in data and str(data[c].dtype) != t]
    return problems


def train(rows):
    model = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
    return model.fit(rows[INPUTS], rows["default"])


print("bank  customers  schema check")
for name, data in banks.items():
    problems = schema_problems(data)
    print(f"  {name}      {len(data):5d}  {'ok' if not problems else 'REFUSED: ' + '; '.join(problems)}")

print()
print("The same pipeline for each bank whose data passed the check (its own data only):")
print("bank  model of yesterday       model of today (retrained)  deployed")
for name, data in banks.items():
    if schema_problems(data):
        continue
    train_rows, test_rows = train_test_split(data, test_size=0.2, stratify=data["default"], random_state=42)
    old_rows = train_rows.iloc[: len(train_rows) * 3 // 4]                 # yesterday: 3/4 of today's data
    results = {}
    for which, rows in [("yesterday", old_rows), ("today", train_rows)]:
        p = train(rows).predict_proba(test_rows[INPUTS])[:, 1]
        results[which] = (len(rows), roc_auc_score(test_rows["default"], p), log_loss(test_rows["default"], p))
    better = results["today"][2] < results["yesterday"][2]                   # lower log loss is better
    y, t = results["yesterday"], results["today"]
    print(f"  {name}   {y[0]:5d} rows AUC {y[1]:.3f} LL {y[2]:.4f}   {t[0]:5d} rows AUC {t[1]:.3f} LL {t[2]:.4f}   "
          f"{'today' if better else 'yesterday (kept)'}")

print()
print("Overnight: bank A's model scores all its customers in one run, and stores the results by customer ID.")
model_a = train(banks["A"])
start = time.perf_counter()
stored = dict(zip(banks["A"]["ID"], model_a.predict_proba(banks["A"][INPUTS])[:, 1]))
batch_seconds = time.perf_counter() - start
some_ids = list(stored)[:1000]
start = time.perf_counter()
for i in some_ids:
    _ = stored[i]
lookup_seconds = (time.perf_counter() - start) / len(some_ids)
one_row = banks["A"][INPUTS].iloc[[0]]
start = time.perf_counter()
for _ in range(100):
    _ = model_a.predict_proba(one_row)
predict_seconds = (time.perf_counter() - start) / 100
print(f"  stored probabilities: {len(stored)}; customer {some_ids[0]}: {stored[some_ids[0]]:.4f}")
print(f"time: scoring all {len(stored)} customers at night: {batch_seconds:.2f} s")
print(f"time: one lookup by customer ID in the day: {lookup_seconds * 1e6:.2f} microseconds")
print(f"time: one prediction by the model for one customer: {predict_seconds * 1e3:.2f} milliseconds")
