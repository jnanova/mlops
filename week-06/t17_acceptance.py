"""T17 demonstration: acceptance checks for the credit model, applied to four candidate models.

Every check has a threshold, written down before the models are tested. A candidate may replace
the champion only if it passes every check. Run in a folder that contains
"default of credit card clients.xls", in the Lab 3 environment.
"""
import io
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "default"])        # SEX is kept here only to form the groups
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
inputs = [c for c in X.columns if c != "SEX"]  # the 22 inputs of Lab 3
sex = X_test["SEX"].to_numpy()
age_group = pd.cut(X_test["AGE"], bins=[20, 29, 39, 49, 59, 79]).to_numpy()


def make_candidates():
    """Four candidates, untrained. The first has the settings of the champion (Lab 3)."""
    return {
        "champion_settings": HistGradientBoostingClassifier(
            learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42),
        "gradient_boosting": HistGradientBoostingClassifier(
            learning_rate=0.1, max_iter=100, random_state=42),
        "random_forest": RandomForestClassifier(
            n_estimators=100, min_samples_leaf=10, n_jobs=-1, random_state=42),
        "logistic_regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    }


def scoring_times_ms(model, repeats=500):
    """Times to score one customer (a different one each time), in milliseconds."""
    rows = [X_test[inputs].iloc[[i]] for i in range(100)]
    times = []
    for i in range(repeats):
        start = time.perf_counter()
        model.predict_proba(rows[i % 100])
        times.append((time.perf_counter() - start) * 1000)
    return np.array(times)


def measure(model, p_champion):
    """Return the measured value of every check for one trained model."""
    p = model.predict_proba(X_test[inputs])[:, 1]
    flagged = p >= 0.5
    values = {}
    values["1 ROC AUC (all)"] = roc_auc_score(y_test, p)
    values["2 recall at 0.5"] = recall_score(y_test, flagged)
    values["3 ROC AUC, worst sex"] = min(
        roc_auc_score(y_test[sex == s], p[sex == s]) for s in (1, 2))
    not_flagged_rate = [(~flagged[sex == s]).mean() for s in (1, 2)]
    values["4 80% rule, sex"] = min(not_flagged_rate) / max(not_flagged_rate)
    values["5 calibration, worst age"] = max(
        abs(p[age_group == g].mean() - y_test[age_group == g].mean())
        for g in np.unique(age_group))
    times = scoring_times_ms(model)
    values["6 mean time, one (ms)"] = times.mean()
    values["7 share over 200 ms"] = (times > 200).mean()
    older = X_test[inputs].copy()
    older["AGE"] += 1
    values["8 changed by AGE + 1"] = ((model.predict_proba(older)[:, 1] >= 0.5) != flagged).sum()
    values["9 AUC drop vs champion"] = (roc_auc_score(y_test, p_champion)
                                        - values["1 ROC AUC (all)"])
    buffer = io.BytesIO()
    joblib.dump(model, buffer)
    values["10 file size (MB)"] = buffer.getbuffer().nbytes / 1_000_000
    return values


# The thresholds: (check, "min" or "max", limit). Agreed with the business before testing.
THRESHOLDS = [
    ("1 ROC AUC (all)", "min", 0.77),
    ("2 recall at 0.5", "min", 0.35),
    ("3 ROC AUC, worst sex", "min", 0.75),
    ("4 80% rule, sex", "min", 0.80),
    ("5 calibration, worst age", "max", 0.05),
    ("6 mean time, one (ms)", "max", 100),
    ("7 share over 200 ms", "max", 0.05),
    ("8 changed by AGE + 1", "max", 60),
    ("9 AUC drop vs champion", "max", 0.005),
    ("10 file size (MB)", "max", 5),
]

candidates = make_candidates()
for model in candidates.values():
    model.fit(X_train[inputs], y_train)
p_champion = candidates["champion_settings"].predict_proba(X_test[inputs])[:, 1]
results = {name: measure(model, p_champion) for name, model in candidates.items()}

names = list(candidates)
letters = "ABCD"
for letter, name in zip(letters, names):
    print(f"Candidate {letter}: {name}")
print()
print(f"{'check':25s} {'limit':>9s}" + "".join(f" {letter:>11s}" for letter in letters))
failed = {name: [] for name in names}
for check, kind, limit in THRESHOLDS:
    line = f"{check:25s} {kind + ' ' + str(limit):>9s}"
    for name in names:
        value = results[name][check]
        passed = value >= limit if kind == "min" else value <= limit
        if not passed:
            failed[name].append(check.split()[0])
        shown = f"{value:.0f}" if check.startswith("8 ") else f"{value:.3f}"
        line += f" {shown:>6s} {'pass' if passed else 'FAIL'}"
    print(line)
print()
for letter, name in zip(letters, names):
    print(f"{letter} {name:20s} " + ("accepted" if not failed[name] else
                                     "refused (failed checks " + ", ".join(failed[name]) + ")"))

# Reproducibility: training the champion's settings again must give exactly the same model.
again = make_candidates()["champion_settings"].fit(X_train[inputs], y_train)
same = np.array_equal(again.predict_proba(X_test[inputs])[:, 1], p_champion)
print(f"\nReproducibility: trained twice, identical probabilities for all test customers: {same}")
