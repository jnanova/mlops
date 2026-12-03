"""T23 demonstration: the textbook's wine experiment, repeated on the credit card data.

The textbook trains a model on the wines with 11% alcohol or more, and uses it on the wines with less.
Here the model (the champion's settings of Lab 3) is trained only on customers aged 30 or more, and
then used on customers aged 21 to 29. A second model is trained only on men, and used on women. A third
model is trained only on customers who were not late with last month's payment (PAY_0 of 0 or less), and used
on customers who were late (PAY_0 of 1 or more).
Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
"""
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
inputs = [c for c in df.columns if c not in ("ID", "SEX", "default")]   # the 22 inputs of Lab 3


def experiment(title, old, new, old_name, new_name):
    """Train on 80% of `old`; compare the other 20% of `old` with all of `new`."""
    old_train, old_test = train_test_split(old, test_size=0.2, stratify=old["default"], random_state=42)
    model = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
    model.fit(old_train[inputs], old_train["default"])
    print(title)
    print(f"    trained on {len(old_train):,} {old_name}")
    print(f"    {'':28s} {'test, ' + old_name:>22s} {new_name:>15s}")
    rows = {}
    for name, part in (("old", old_test), ("new", new)):
        prob = model.predict_proba(part[inputs])[:, 1]
        rows[name] = [len(part), part["AGE"].mean(), part["LIMIT_BAL"].mean(), part["default"].mean(), prob.mean(),
                      roc_auc_score(part["default"], prob), recall_score(part["default"], prob >= 0.5)]
    labels = ["customers", "mean AGE", "mean LIMIT_BAL", "actual default rate", "mean predicted probability",
              "ROC AUC", "recall (threshold 0.5)"]
    formats = ["{:,.0f}", "{:.1f}", "{:,.0f}", "{:.3f}", "{:.3f}", "{:.3f}", "{:.3f}"]
    for i, (label, fmt) in enumerate(zip(labels, formats)):
        print(f"    {label:28s} {fmt.format(rows['old'][i]):>22s} {fmt.format(rows['new'][i]):>15s}")
    print()


experiment("1. By age (AGE is an input of the model)",
           df[df["AGE"] >= 30], df[df["AGE"] <= 29], "aged 30 or more", "aged 21 to 29")
experiment("2. By sex (SEX is not an input of the model)",
           df[df["SEX"] == 1], df[df["SEX"] == 2], "men", "women")
experiment("3. By last month's payment status (PAY_0, the input most strongly related to default)",
           df[df["PAY_0"] <= 0], df[df["PAY_0"] >= 1], "not late", "late")
