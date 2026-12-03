"""T40 demonstration: after the drift warning for the young customers, is the champion still good for them,
and would a model retrained with their outcomes be better?

Part 1 computes row 7 of the monitoring plan (T38) for the test customers aged 21 to 29, whose outcomes are
known in the data, and the permutation importance of the champion's inputs. Part 2 trains a challenger with the settings of the champion on the training customers plus
half of the young test customers, and compares the two models on the other half: the same customers for both
(a paired comparison, T24): a paired t-test of the log loss per customer, as in T24, and a paired
bootstrap of the ROC AUC.
Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls" and the file
model.joblib of the project's folder export/ (Lab 7). It uses the same split as train.py (80/20, stratified,
seed 42).
"""
import numpy as np
import pandas as pd
import joblib
from scipy.stats import ttest_rel
from sklearn.base import clone
from sklearn.inspection import permutation_importance
from sklearn.metrics import log_loss, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "default"])
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
champion = joblib.load("model.joblib")
inputs = list(champion.feature_names_in_)
young = X_test["AGE"] <= 29
X_young, y_young = X_test.loc[young, inputs], y_test[young]

print("Part 1. Row 7 of the monitoring plan for the young test customers (outcomes known)")
for name, Xs, ys in [("all test customers", X_test[inputs], y_test), ("aged 21 to 29", X_young, y_young)]:
    p = champion.predict_proba(Xs)[:, 1]
    print(f"    {name:18s} customers {len(ys):5d}   ROC AUC {roc_auc_score(ys, p):.3f}   "
          f"recall {recall_score(ys, p >= 0.5):.3f}   calibration gap {p.mean() - ys.mean():+.3f}")
print("    Warning limits of row 7 (T17): ROC AUC under 0.77, recall under 0.35, gap over 0.05")
imp = permutation_importance(champion, X_test[inputs], y_test, scoring="roc_auc", n_repeats=5, random_state=42)
rank = pd.Series(imp.importances_mean, index=inputs).sort_values(ascending=False)
print("    The inputs the champion uses most (permutation importance on all test customers, T24): "
      + ", ".join(f"{c} {v:.4f}" for c, v in rank.head(3).items()))
for c in ["AGE", "MARRIAGE"]:
    print(f"    {c}: {rank[c]:.4f}, number {list(rank.index).index(c) + 1} of {len(rank)}")

print("\nPart 2. A challenger trained with the outcomes of half of the young customers")
X_add, X_check, y_add, y_check = train_test_split(X_young, y_young, test_size=0.5, stratify=y_young,
                                                  random_state=42)
challenger = clone(champion).fit(pd.concat([X_train[inputs], X_add]), pd.concat([y_train, y_add]))
print(f"    training customers: champion {len(X_train)}, challenger {len(X_train) + len(X_add)}; "
      f"compared on the other {len(X_check)} young customers ({int(y_check.sum())} of them defaulted)")
p_old = champion.predict_proba(X_check)[:, 1]
p_new = challenger.predict_proba(X_check)[:, 1]
y_check = y_check.to_numpy()
for name, p in [("champion", p_old), ("challenger", p_new)]:
    print(f"    {name:10s}  ROC AUC {roc_auc_score(y_check, p):.3f}   log loss {log_loss(y_check, p):.4f}   "
          f"recall {recall_score(y_check, p >= 0.5):.3f}")

# Paired t-test of the log loss of each customer (T24): -log(p) if the customer defaulted, -log(1 - p) if not.
loss_old = np.where(y_check == 1, -np.log(p_old), -np.log(1 - p_old))
loss_new = np.where(y_check == 1, -np.log(p_new), -np.log(1 - p_new))
print(f"    log loss of the challenger minus the champion, per customer: mean {np.mean(loss_new - loss_old):+.4f}; "
      f"paired t-test p-value {ttest_rel(loss_new, loss_old).pvalue:.3f}")

# Paired bootstrap: draw the same customers for both models, 1,000 times.
rng = np.random.default_rng(1)
diffs = []
for _ in range(1000):
    i = rng.integers(0, len(y_check), size=len(y_check))
    diffs.append(roc_auc_score(y_check[i], p_new[i]) - roc_auc_score(y_check[i], p_old[i]))
diffs = np.array(diffs)
print(f"    ROC AUC of the challenger minus the champion: {np.mean(diffs):+.4f} on average over 1,000 "
      f"resamples; 90% of the differences lie between {np.quantile(diffs, 0.05):+.4f} and "
      f"{np.quantile(diffs, 0.95):+.4f}; the challenger is better in {np.mean(diffs > 0):.0%} of them")
