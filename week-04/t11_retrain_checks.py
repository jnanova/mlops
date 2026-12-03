"""T11 demonstration: check new training data, retrain, and compare the new
version with the current one on the same data.

Run in a folder that contains "default of credit card clients.xls", in the Lab 3 environment.
"""
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)


def new_model():
    """The settings of the Lab 3 champion (gradient_boosting_small)."""
    return HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100,
                                          max_leaf_nodes=7, random_state=42)


def check_new_data(new, old):
    """Return a list of problems found in the new training data."""
    problems = []
    if new.isna().sum().sum() > 0:
        problems.append("missing values")
    for col in old.columns:
        old_mean, new_mean = old[col].mean(), new[col].mean()
        if abs(new_mean - old_mean) > 0.5 * abs(old_mean):
            problems.append(f"{col}: mean {new_mean:,.1f}, before {old_mean:,.1f}")
    return problems


# Version 1: the current model, trained on the old training data.
v1 = new_model().fit(X_train, y_train)
p1 = v1.predict_proba(X_test)[:, 1]

# New training data arrives. We imitate two cases with 12,000 rows of the old data:
# a normal batch, and a batch in which an upstream system has started to send
# LIMIT_BAL in thousands of NT dollars (the unit change of T6).
batch = X_train.sample(n=12000, random_state=1)
normal = batch
changed = batch.assign(LIMIT_BAL=batch["LIMIT_BAL"] / 1000)

print(f"Version 1 on the test set: ROC AUC {roc_auc_score(y_test, p1):.3f}, "
      f"mean probability {p1.mean():.3f}")
for name, new_X in [("normal batch", normal), ("changed batch", changed)]:
    print()
    print(f"New data: {name}")
    problems = check_new_data(new_X, X_train)
    print("  Data checks:", "; ".join(problems) if problems else "no problems found")
    v2 = new_model().fit(new_X, y_train[new_X.index])
    p2 = v2.predict_proba(X_test)[:, 1]
    changed_decisions = ((p1 >= 0.5) != (p2 >= 0.5)).sum()
    print(f"  Version 2 on the same test set: ROC AUC {roc_auc_score(y_test, p2):.3f}, "
          f"mean probability {p2.mean():.3f}")
    print(f"  Customers whose decision (threshold 0.5) differs from version 1: {changed_decisions}")
