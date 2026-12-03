"""T13 demonstration: what each model of the Lab 2 zoo contains, how well it does on new data,
how long it takes to score, and how much it changes when the training data changes a little.

Run in a folder that contains "default of credit card clients.xls", in the Lab 3 environment.
"""
import io
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)


def make_models():
    """The models of the Lab 2 zoo, with the same settings (untrained)."""
    return {
        "logistic_regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "decision_tree": DecisionTreeClassifier(max_depth=5, random_state=42),
        "random_forest": RandomForestClassifier(
            n_estimators=100, min_samples_leaf=10, n_jobs=-1, random_state=42),
        "gradient_boosting": HistGradientBoostingClassifier(random_state=42),
        "sklearn_mlp": make_pipeline(
            StandardScaler(),
            MLPClassifier(hidden_layer_sizes=(32, 16), early_stopping=True,
                          max_iter=200, random_state=42)),
    }


def contents(name, model):
    """A short description of the numbers the trained model stores."""
    if name == "logistic_regression":
        scaler, lr = model[0], model[1]
        return (f"scaler: {scaler.mean_.size} means + {scaler.scale_.size} scales; "
                f"regression: {lr.coef_.size} weights + {lr.intercept_.size} intercept")
    if name == "decision_tree":
        return f"1 tree with {model.tree_.node_count} nodes ({model.get_n_leaves()} leaves)"
    if name == "random_forest":
        nodes = sum(tree.tree_.node_count for tree in model.estimators_)
        return f"{len(model.estimators_)} trees with {nodes} nodes in total"
    if name == "gradient_boosting":
        return f"{model.n_iter_} trees (training stopped early), each with at most 31 leaves"
    if name == "sklearn_mlp":
        scaler, mlp = model[0], model[1]
        weights = sum(w.size for w in mlp.coefs_) + sum(b.size for b in mlp.intercepts_)
        return f"scaler: {scaler.mean_.size} + {scaler.scale_.size}; network: {weights} weights and biases"


def file_size_kb(model):
    """Size of the model when saved with joblib (as in Lab 2), in kilobytes."""
    buffer = io.BytesIO()
    joblib.dump(model, buffer)
    return buffer.getbuffer().nbytes / 1000


models = make_models()
for model in models.values():
    model.fit(X_train, y_train)

print("1. What each trained model contains")
for name, model in models.items():
    print(f"   {name:20s} {contents(name, model)}; file {file_size_kb(model):,.0f} kB")

# The scaler is part of the logistic regression model: use the regression without it.
lr_only = models["logistic_regression"][1]
p_right = models["logistic_regression"].predict_proba(X_test)[:, 1]
p_wrong = lr_only.predict_proba(X_test.to_numpy())[:, 1]
print("\n   Logistic regression on the test customers:")
print(f"   with its scaler:    mean probability {p_right.mean():.3f}, "
      f"customers with probability >= 0.5: {(p_right >= 0.5).sum()}")
print(f"   without its scaler: mean probability {p_wrong.mean():.3f}, "
      f"customers with probability >= 0.5: {(p_wrong >= 0.5).sum()}")

print("\n2. ROC AUC on the training data and on the test data")
for name, model in models.items():
    auc_train = roc_auc_score(y_train, model.predict_proba(X_train)[:, 1])
    auc_test = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    print(f"   {name:20s} train {auc_train:.3f}   test {auc_test:.3f}   difference {auc_train - auc_test:.3f}")

print("\n3. Scoring time (your times will be different; compare the order)")
one_customer = X_test.iloc[[0]]
for name, model in models.items():
    batch = []
    for _ in range(5):
        start = time.perf_counter()
        model.predict_proba(X_test)
        batch.append(time.perf_counter() - start)
    start = time.perf_counter()
    for _ in range(200):
        model.predict_proba(one_customer)
    single = (time.perf_counter() - start) / 200
    print(f"   {name:20s} 6,000 customers at once: {min(batch) * 1000:7.1f} ms   "
          f"one customer: {single * 1000:6.2f} ms")

print("\n4. Train again without 240 training rows (1%); how many test decisions change?")
rng = np.random.default_rng(0)
keep = rng.permutation(len(X_train))[240:]
for name, model_b in make_models().items():
    model_b.fit(X_train.iloc[keep], y_train.iloc[keep])
    p_a = models[name].predict_proba(X_test)[:, 1]
    p_b = model_b.predict_proba(X_test)[:, 1]
    changed = int(((p_a >= 0.5) != (p_b >= 0.5)).sum())
    print(f"   {name:20s} changed decisions: {changed:4d} of 6000   "
          f"largest change in probability: {np.abs(p_a - p_b).max():.3f}   "
          f"test ROC AUC: {roc_auc_score(y_test, p_b):.3f}")
