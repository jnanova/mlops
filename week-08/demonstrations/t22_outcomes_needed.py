"""T22 demonstration: how many known outcomes does one check of the model need?

The champion's settings (Lab 3) are trained on the 24,000 training customers. Then the ROC AUC is
computed on 200 random groups of test customers, for groups of different sizes. Each group plays the
part of "the customers whose outcomes became known this month". The customers of a group are drawn with
replacement (a customer can be drawn twice), so that each group behaves like a new random sample of customers
like the test customers. The model and the kind of customers are the same in every group, so every
difference between the groups comes from chance alone.
Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

model = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
model.fit(X_train, y_train)
p = model.predict_proba(X_test)[:, 1]
y_test = y_test.to_numpy()
print(f"ROC AUC on all 6,000 test customers: {roc_auc_score(y_test, p):.3f}")
print()
print("customers in a group   lowest   5% of groups below   95% of groups below   highest")
rng = np.random.default_rng(42)
for n in [250, 500, 1000, 2000, 4000]:
    aucs = []
    for _ in range(200):
        rows = rng.choice(len(y_test), size=n, replace=True)
        aucs.append(roc_auc_score(y_test[rows], p[rows]))
    low, high = np.percentile(aucs, [5, 95])
    print(f"{n:>19,}   {min(aucs):.3f}   {low:>18.3f}   {high:>19.3f}   {max(aucs):.3f}")
