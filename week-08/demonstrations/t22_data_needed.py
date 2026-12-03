"""T22 demonstration: how much labelled data does one retraining need?

The champion's settings (Lab 3) are trained on random parts of the training set of different sizes,
5 times for each size (different random parts), and each model is evaluated on the same 6,000 test
customers. Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
"""
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

print("training customers   ROC AUC on the 6,000 test customers (5 random parts)   lowest   highest")
for n in [300, 1000, 3000, 10000, len(X_train)]:
    aucs = []
    for seed in range(5):
        if n < len(X_train):
            X_part, _, y_part, _ = train_test_split(X_train, y_train, train_size=n, stratify=y_train, random_state=seed)
        else:
            X_part, y_part = X_train, y_train
        model = HistGradientBoostingClassifier(
            learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42).fit(X_part, y_part)
        aucs.append(roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]))
    values = " ".join(f"{a:.3f}" for a in aucs)
    print(f"{n:>18,}   {values:<53}   {min(aucs):.3f}    {max(aucs):.3f}")
