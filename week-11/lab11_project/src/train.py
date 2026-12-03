"""Train one model, as described in config.yaml and a model settings file, and record the run in MLflow.

Usage (from the project folder):  python src/train.py model_settings/gradient_boosting.yaml
"""
import sys
import time
from pathlib import Path

import mlflow
import mlflow.sklearn
import yaml
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from data import load_data, split_data
from metrics import compute_metrics

# Types inside the saved model files that the skops format does not trust by default.
# We trained these models ourselves, so we declare these types as trusted.
TRUSTED_TYPES = {
    "logistic_regression": [],
    "random_forest": ["sklearn.tree._tree.Tree"],
    "gradient_boosting": ["sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor"],
}


def build_model(name, params):
    """Return an untrained model of the given type, with the given settings."""
    if name == "logistic_regression":
        return make_pipeline(StandardScaler(), LogisticRegression(**params))
    if name == "random_forest":
        return RandomForestClassifier(**params)
    if name == "gradient_boosting":
        return HistGradientBoostingClassifier(**params)
    raise ValueError(f"Unknown model type: {name}")


def main(settings_file):
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    with open(settings_file) as f:
        settings = yaml.safe_load(f)

    df = load_data(config["data"]["path"])
    X_train, X_test, y_train, y_test = split_data(
        df, test_size=config["split"]["test_size"], seed=config["split"]["seed"])
    X_train = X_train.drop(columns=config["exclude_columns"])
    X_test = X_test.drop(columns=config["exclude_columns"])

    mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
    mlflow.set_experiment(config["mlflow"]["experiment"])

    with mlflow.start_run(run_name=Path(settings_file).stem) as run:
        model = build_model(settings["model"], settings["params"])
        start = time.perf_counter()
        model.fit(X_train, y_train)
        train_seconds = time.perf_counter() - start

        y_prob = model.predict_proba(X_test)[:, 1]
        metrics = compute_metrics(y_test, y_prob, threshold=config["threshold"])
        metrics["train_seconds"] = train_seconds

        mlflow.log_param("model", settings["model"])
        mlflow.log_params(settings["params"])
        mlflow.log_param("test_size", config["split"]["test_size"])
        mlflow.log_param("seed", config["split"]["seed"])
        mlflow.log_param("exclude_columns", ",".join(config["exclude_columns"]))
        mlflow.log_param("n_features", X_train.shape[1])
        mlflow.log_param("threshold", config["threshold"])
        mlflow.log_metrics(metrics)
        mlflow.log_artifact("config.yaml")
        mlflow.log_artifact(settings_file)
        mlflow.sklearn.log_model(
            model,
            name="model",
            input_example=X_train.head(5),
            skops_trusted_types=TRUSTED_TYPES[settings["model"]],
        )

        print(f"Run ID: {run.info.run_id}")
        for name, value in metrics.items():
            print(f"{name:14s} {value:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
