"""T24 demonstration: input drift tests on the credit card data.

Reference data: the 24,000 training customers. Two new batches are compared with it:
  batch A: the 6,000 test customers (the same kind of customers as the training data);
  batch B: the 1,912 test customers aged 21 to 29 (the "new month" of T10).
Part 1 applies a Kolmogorov-Smirnov test to each numeric input and a chi-squared test to each
category input. Part 2 shows that a large batch makes a very small change "significant".
Part 3 trains a domain classifier.
Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
"""
import numpy as np
import pandas as pd
from scipy.stats import chisquare, ks_2samp
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
batches = {"A": X_test, "B": X_test[X_test["AGE"] <= 29]}

NUMERIC = ["LIMIT_BAL", "AGE"] + [f"BILL_AMT{i}" for i in range(1, 7)] + [f"PAY_AMT{i}" for i in range(1, 7)]
CATEGORY = ["EDUCATION", "MARRIAGE", "PAY_0"] + [f"PAY_{i}" for i in range(2, 7)]


def groups(column, values):
    """The groups of a category input that the chi-squared test compares (rare codes are joined)."""
    if column == "EDUCATION":      # 1 graduate school, 2 university, 3 high school, other codes
        return values.where(values.isin([1, 2, 3]), 0)
    if column == "MARRIAGE":       # 1 married, 2 single, other codes
        return values.where(values.isin([1, 2]), 0)
    return values.clip(upper=1)    # PAY_x: -2, -1, 0, and 1 for "late by one month or more"


def chi_squared(column, reference, batch):
    """Do the counts of the groups in the batch match the shares of the groups in the reference data?"""
    shares = groups(column, reference).value_counts(normalize=True).sort_index()
    observed = groups(column, batch).value_counts().reindex(shares.index, fill_value=0)
    expected = shares * len(batch)
    assert expected.min() >= 5, (column, expected.min())    # a condition of the chi-squared test
    return chisquare(observed, expected).pvalue


def show(p):
    return "below 0.001" if p < 0.001 else f"{p:.3f}"


print(f"Batch A: {len(batches['A']):,} customers; batch B: {len(batches['B']):,} customers")
print()
print("Part 1. p-values (a small p-value: the batch is probably different from the training data)")
print(f"    {'input':10s} {'test':16s} {'batch A':>12s} {'batch B':>12s}")
for column in NUMERIC + CATEGORY:
    if column in NUMERIC:
        test, p = "Kolmogorov-Smirnov", [ks_2samp(X_train[column], b[column]).pvalue for b in batches.values()]
    else:
        test, p = "chi-squared", [chi_squared(column, X_train[column], b[column]) for b in batches.values()]
    print(f"    {column:10s} {test:18s} {show(p[0]):>10s} {show(p[1]):>12s}")
print()

print("Part 2. Every customer of a batch is made one year older (AGE + 1); Kolmogorov-Smirnov test on AGE")
print(f"    {'customers in the batch':24s} {'mean AGE, training':>19s} {'mean AGE, batch':>16s} {'p-value':>12s}")
rng = np.random.default_rng(42)
for n in [100, 300, 1000, 6000]:
    older = X_test["AGE"].iloc[rng.choice(len(X_test), size=n, replace=False)] + 1
    p = ks_2samp(X_train["AGE"], older).pvalue
    print(f"    {n:<24,} {X_train['AGE'].mean():>19.1f} {older.mean():>16.1f} {show(p):>12s}")
print()

print("Part 3. Domain classifier: can a model tell the training customers from the batch?")
for name, batch in batches.items():
    both = pd.concat([X_train, batch])
    origin = np.r_[np.zeros(len(X_train)), np.ones(len(batch))]       # 0: training data, 1: batch
    D_fit, D_check, o_fit, o_check = train_test_split(both, origin, test_size=0.3, stratify=origin, random_state=42)
    domain = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
    domain.fit(D_fit, o_fit)
    auc = roc_auc_score(o_check, domain.predict_proba(D_check)[:, 1])
    imp = permutation_importance(domain, D_check, o_check, scoring="roc_auc", n_repeats=5, random_state=42)
    top = pd.Series(imp.importances_mean, index=both.columns).sort_values(ascending=False).head(3)
    print(f"    batch {name}: ROC AUC {auc:.3f}; most useful inputs: "
          + ", ".join(f"{c} ({v:.3f})" for c, v in top.items()))
