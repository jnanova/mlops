"""T37 demonstration: the numbers of the model card of our champion.

Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls" and the file
model.joblib of the project's folder export/ (Lab 7). It uses the same split as train.py (80/20, stratified,
seed 42) and the 22 inputs without SEX.
"""
import numpy as np
import pandas as pd
import joblib
from sklearn.metrics import (accuracy_score, brier_score_loss, f1_score, precision_score, recall_score,
                             roc_auc_score)
from sklearn.model_selection import train_test_split
from scipy.stats import ks_2samp

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "default"])
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
model = joblib.load("model.joblib")
prob = model.predict_proba(X_test.drop(columns=["SEX"]))[:, 1]
flag = prob >= 0.5
y_test = y_test.to_numpy()

print("1. Data")
print(f"   customers {len(df)}, defaults {y.sum()} ({y.mean():.2%}); training {len(X_train)}, test {len(X_test)}")
print(f"   inputs used by the model: {len(model.feature_names_in_)} (all columns except ID, SEX and the target)")

print("\n2. The whole test set (threshold 0.5)")
print(f"   ROC AUC {roc_auc_score(y_test, prob):.3f}   Gini {2 * roc_auc_score(y_test, prob) - 1:.3f}   "
      f"KS {ks_2samp(prob[y_test == 1], prob[y_test == 0]).statistic:.3f}")
print(f"   accuracy {accuracy_score(y_test, flag):.3f}   precision {precision_score(y_test, flag):.3f}   "
      f"recall {recall_score(y_test, flag):.3f}   F1 {f1_score(y_test, flag):.3f}")
print(f"   flagged {flag.sum()} of {len(flag)} ({flag.mean():.1%});   actual default rate {y_test.mean():.3f}, "
      f"mean probability {prob.mean():.3f};   Brier score {brier_score_loss(y_test, prob):.4f}")

sex = X_test["SEX"].to_numpy()
age = X_test["AGE"].to_numpy()
groups = {"male": sex == 1, "female": sex == 2}
for low, high in [(21, 29), (30, 39), (40, 49), (50, 59), (60, 79)]:
    groups[f"age {low}-{high}"] = (age >= low) & (age <= high)
print("\n3. Groups (SEX is not an input of the model, but it is in the data)")
print(f"   {'group':10s} {'customers':>9s} {'actual':>7s} {'mean p':>7s} {'gap':>7s} {'flagged':>8s} "
      f"{'recall':>7s} {'ROC AUC':>8s}")
for name, g in groups.items():
    gap = prob[g].mean() - y_test[g].mean()
    print(f"   {name:10s} {g.sum():9d} {y_test[g].mean():7.3f} {prob[g].mean():7.3f} {gap:+7.3f} "
          f"{flag[g].mean():8.3f} {recall_score(y_test[g], flag[g]):7.3f} {roc_auc_score(y_test[g], prob[g]):8.3f}")

print("\n4. The 80% rule (smaller rate / larger rate of an outcome between groups)")
for label, names in [("sex", ["male", "female"]), ("age", [n for n in groups if n.startswith("age")])]:
    for outcome, rates in [("not flagged", [1 - flag[groups[n]].mean() for n in names]),
                           ("flagged", [flag[groups[n]].mean() for n in names])]:
        print(f"   {label:3s}, outcome '{outcome}': {min(rates):.3f} / {max(rates):.3f} = {min(rates) / max(rates):.2f}")

print("\n5. Customers outside the training ranges of input_schema.json (Lab 5) in the test set")
lo, hi = X_train.drop(columns=["SEX"]).min(), X_train.drop(columns=["SEX"]).max()
outside = ((X_test.drop(columns=["SEX"]) < lo) | (X_test.drop(columns=["SEX"]) > hi)).any(axis=1)
print(f"   {outside.sum()} of {len(X_test)}")
