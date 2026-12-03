# T29 demonstration: calibration of our models' probabilities, before and after.
# Run with the Lab 3 environment, in a folder that contains the data file.
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])          # the champion's 22 inputs
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)


def champion_settings(**extra):
    return HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42, **extra)


def report(name, prob):
    """One line of results on the 6,000 test customers."""
    flag = prob >= 0.5
    print(f"{name:34s} {roc_auc_score(y_test, prob):7.3f} {brier_score_loss(y_test, prob):6.4f} {prob.mean():9.3f} "
          f"{flag.sum():7d} {recall_score(y_test, flag):6.3f}")


def curve(name, prob, order_by=None):
    """The calibration curve in numbers: the test customers ordered by a probability (normally the model's own) and
    cut into 10 groups of 600; for each group, the mean predicted probability and the actual default rate."""
    order = np.argsort(order_by if order_by is not None else prob, kind="stable")
    groups = np.array_split(order, 10)
    predicted = np.array([prob[g].mean() for g in groups])
    actual = np.array([y_test.to_numpy()[g].mean() for g in groups])
    print(f"{name}")
    print("  mean predicted: " + " ".join(f"{p:5.3f}" for p in predicted))
    print("  actual rate:    " + " ".join(f"{a:5.3f}" for a in actual))
    print(f"  largest gap: {np.abs(actual - predicted).max():.3f}")


header = f"{'model':34s} {'ROC AUC':>7s} {'Brier':>6s} {'mean prob':>9s} {'flagged':>7s} {'recall':>6s}"
print(f"Test set: {len(y_test)} customers, actual default rate {y_test.mean():.3f}\n")
print("Part 1: three models trained on all 24,000 training customers")
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)
gb = champion_settings().fit(X_train, y_train)
gbw = champion_settings(class_weight="balanced").fit(X_train, y_train)
models = {"logistic regression (Lab 3)": lr, "gradient boosting (champion)": gb,
          "gradient boosting, balanced weights": gbw}
print(header)
for name, model in models.items():
    report(name, model.predict_proba(X_test)[:, 1])
print()
for name, model in models.items():
    curve(name, model.predict_proba(X_test)[:, 1])

print("\nPart 2: calibration of the model with balanced weights")
# The model is trained on 75% of the training customers; the other 25% are kept for the calibration.
X_fit, X_cal, y_fit, y_cal = train_test_split(X_train, y_train, test_size=0.25, stratify=y_train, random_state=42)
model = champion_settings(class_weight="balanced").fit(X_fit, y_fit)
p_cal = model.predict_proba(X_cal)[:, 1]
p_test = model.predict_proba(X_test)[:, 1]


def logit(p):
    return np.log(p / (1 - p))


platt = LogisticRegression().fit(logit(p_cal).reshape(-1, 1), y_cal)
iso = IsotonicRegression(out_of_bounds="clip").fit(p_cal, y_cal)
p_platt = platt.predict_proba(logit(p_test).reshape(-1, 1))[:, 1]
p_iso = iso.predict(p_test)
print(f"Training: {len(y_fit)} customers; calibration: {len(y_cal)} customers")
print(f"Platt scaling: calibrated = 1 / (1 + exp(-({platt.coef_[0][0]:.3f} * logit(p) + ({platt.intercept_[0]:.3f}))))")
print(header)
report("before calibration", p_test)
report("after Platt scaling", p_platt)
report("after isotonic regression", p_iso)
print()
# The same 10 groups for all three: the customers ordered by the probability before calibration.
curve("before calibration", p_test)
curve("after Platt scaling", p_platt, order_by=p_test)
curve("after isotonic regression", p_iso, order_by=p_test)
print(f"\nChanged order of two customers by Platt scaling: {np.any(np.diff(p_platt[np.argsort(p_test)]) < 0)}")
print(f"Different probabilities before isotonic regression: {len(np.unique(p_test))}; after: {len(np.unique(p_iso))}")
