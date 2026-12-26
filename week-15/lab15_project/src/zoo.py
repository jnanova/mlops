"""Lab 2: train several scikit-learn models on the same split and compare them."""
import time
from pathlib import Path

import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from data import SEED, load_data, split_data
from metrics import compute_metrics

MODELS_DIR = Path("models")
RESULTS_FILE = Path("reports/zoo_results.csv")

MODELS = {
    "baseline": DummyClassifier(strategy="prior"),
    "logistic_regression": make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=1000)),
    "decision_tree": DecisionTreeClassifier(max_depth=5, random_state=SEED),
    "random_forest": RandomForestClassifier(
        n_estimators=100, min_samples_leaf=10, n_jobs=-1, random_state=SEED),
    "gradient_boosting": HistGradientBoostingClassifier(random_state=SEED),
    "sklearn_mlp": make_pipeline(
        StandardScaler(),
        MLPClassifier(hidden_layer_sizes=(32, 16), early_stopping=True,
                      max_iter=200, random_state=SEED)),
}


def main():
    X_train, X_test, y_train, y_test = split_data(load_data())
    print(f"Training rows: {len(X_train)}, test rows: {len(X_test)}, inputs: {X_train.shape[1]}")

    MODELS_DIR.mkdir(exist_ok=True)
    RESULTS_FILE.parent.mkdir(exist_ok=True)

    rows = []
    for name, model in MODELS.items():
        start = time.perf_counter()
        model.fit(X_train, y_train)
        train_seconds = time.perf_counter() - start

        y_prob = model.predict_proba(X_test)[:, 1]
        row = {"model": name}
        row.update(compute_metrics(y_test, y_prob))
        row["train_seconds"] = train_seconds
        rows.append(row)

        joblib.dump(model, MODELS_DIR / f"{name}.joblib")
        print(f"Trained and saved: {name}")

    results = pd.DataFrame(rows).set_index("model").round(3)
    results.to_csv(RESULTS_FILE)
    print()
    print(results.to_string())


if __name__ == "__main__":
    main()
