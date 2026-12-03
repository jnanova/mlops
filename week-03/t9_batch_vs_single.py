# T9 demonstration (part 3): score the 6,000 test customers in one batch, and one at a time.
import time

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
features = [c for c in df.columns if c not in ("ID", "default")]
X_train, X_test, y_train, y_test = train_test_split(
    df[features], df["default"], test_size=0.2, stratify=df["default"], random_state=42)
model = HistGradientBoostingClassifier(random_state=42).fit(X_train, y_train)

# Batch scoring: one call for all customers.
start = time.perf_counter()
batch = model.predict_proba(X_test)[:, 1]
batch_seconds = time.perf_counter() - start

# One at a time: one call per customer, as a live service receives them.
start = time.perf_counter()
single = [model.predict_proba(X_test.iloc[[i]])[0, 1] for i in range(len(X_test))]
single_seconds = time.perf_counter() - start

n = len(X_test)
print(f"Customers scored: {n}")
print(f"Batch:         {batch_seconds:.3f} seconds in total, "
      f"{1000 * batch_seconds / n:.3f} milliseconds per customer")
print(f"One at a time: {single_seconds:.3f} seconds in total, "
      f"{1000 * single_seconds / n:.3f} milliseconds per customer")
print(f"Largest difference between the two sets of probabilities: {abs(batch - single).max()}")
