"""T15 demonstration: choosing a metric, choosing a hyperparameter with cross-validation,
a data leak, and checking the model on subgroups (with the 80% rule).

Run in a folder that contains "default of credit card clients.xls", in the Lab 3 environment.
"""
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)


def gb(leaves):
    """Gradient boosting with the Lab 3 settings, except the number of leaves per tree."""
    return HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100,
                                          max_leaf_nodes=leaves, random_state=42)


# 1. A model that always predicts "no default".
always_no = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
pred = always_no.predict(X_test)
print("1. The model that always predicts 'no default', on the test set")
print(f"   accuracy {accuracy_score(y_test, pred):.3f}   "
      f"precision {precision_score(y_test, pred, zero_division=0):.3f}   "
      f"recall {recall_score(y_test, pred):.3f}   "
      f"ROC AUC {roc_auc_score(y_test, always_no.predict_proba(X_test)[:, 1]):.3f}")

# 2. Choose max_leaf_nodes with 3-fold cross-validation on the training data only.
#    The test set is not used here.
folds = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
print("\n2. 3-fold cross-validation on the 24,000 training rows (ROC AUC)")
print(f"   {'max_leaf_nodes':>14s} {'fold 1':>7s} {'fold 2':>7s} {'fold 3':>7s} {'mean':>7s} {'on training folds':>18s}")
best_leaves, best_mean = None, 0.0
for leaves in [2, 7, 31, 127]:
    scores = cross_validate(gb(leaves), X_train, y_train, cv=folds,
                            scoring="roc_auc", return_train_score=True)
    val = scores["test_score"]
    print(f"   {leaves:14d} {val[0]:7.3f} {val[1]:7.3f} {val[2]:7.3f} {val.mean():7.3f} "
          f"{scores['train_score'].mean():18.3f}")
    if val.mean() > best_mean:
        best_leaves, best_mean = leaves, val.mean()
final = gb(best_leaves).fit(X_train, y_train)
print(f"   Best: max_leaf_nodes = {best_leaves}. Trained on all training rows, "
      f"used once on the test set: ROC AUC {roc_auc_score(y_test, final.predict_proba(X_test)[:, 1]):.3f}")

# From here on: the settings of the Lab 3 champion (max_leaf_nodes = 7).
champion = gb(7).fit(X_train, y_train)
prob = champion.predict_proba(X_test)[:, 1]
print(f"   The Lab 3 champion's settings (max_leaf_nodes = 7), on the test set: ROC AUC "
      f"{roc_auc_score(y_test, prob):.3f}")

# 3. A data leak. We invent a column that the bank knows only AFTER the outcome:
#    "the collections team called the customer next month" (90% of defaulters, 5% of the others).
rng = np.random.default_rng(42)
called = np.where(y == 1, rng.random(len(y)) < 0.90, rng.random(len(y)) < 0.05).astype(int)
X_leak = X.assign(called_next_month=called)
leak_model = gb(7).fit(X_leak.loc[X_train.index], y_train)
leak_auc = roc_auc_score(y_test, leak_model.predict_proba(X_leak.loc[X_test.index])[:, 1])
print(f"\n3. With the invented column 'called_next_month': test ROC AUC {leak_auc:.3f} (without it: "
      f"{roc_auc_score(y_test, prob):.3f})")

# 4. Subgroups: does the champion treat groups differently? (SEX is not an input, but we know it.)
flag = prob >= 0.5
groups = {
    "male (SEX=1)": (df.loc[X_test.index, "SEX"] == 1).to_numpy(),
    "female (SEX=2)": (df.loc[X_test.index, "SEX"] == 2).to_numpy(),
}
for low, high in [(21, 29), (30, 39), (40, 49), (50, 59), (60, 79)]:
    groups[f"age {low}-{high}"] = X_test["AGE"].between(low, high).to_numpy()
print("\n4. Subgroups of the test set (threshold 0.5)")
print(f"   {'group':16s} {'customers':>9s} {'actual rate':>11s} {'mean prob.':>10s} {'flagged':>8s} {'recall':>7s}")
for name, g in groups.items():
    print(f"   {name:16s} {g.sum():9d} {y_test[g].mean():11.3f} {prob[g].mean():10.3f} "
          f"{flag[g].mean():8.3f} {recall_score(y_test[g], flag[g]):7.3f}")

# The 80% rule compares the rate of one outcome between groups: the smaller rate divided by the larger.
for label, names in [("sex", ["male (SEX=1)", "female (SEX=2)"]),
                     ("age groups", [n for n in groups if n.startswith("age")])]:
    rates = {"flagged": [flag[groups[n]].mean() for n in names]}
    rates["not flagged"] = [1 - r for r in rates["flagged"]]
    for outcome, r in rates.items():
        print(f"   80% rule, {label}, outcome '{outcome}': {min(r):.3f} / {max(r):.3f} = {min(r) / max(r):.2f}")
