"""Check the registered "champion" model on the test set: overall, by sex and by age group.

Usage (from the project folder):  python src/evaluate.py
"""
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from mlflow import MlflowClient
from sklearn.metrics import roc_auc_score

from data import load_data, split_data
from metrics import compute_metrics


def report(label, y_true, y_prob, threshold):
    """Print one line: number of customers, actual and predicted default rates, recall, ROC AUC."""
    m = compute_metrics(y_true, y_prob, threshold=threshold)
    print(f"{label:10s} {len(y_true):9d} {y_true.mean():11.3f} {y_prob.mean():10.3f} "
          f"{m['recall']:7.3f} {roc_auc_score(y_true, y_prob):8.3f}")


def main():
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
    name = config["mlflow"]["registered_model"]

    version = MlflowClient().get_model_version_by_alias(name, "champion")
    model = mlflow.sklearn.load_model(f"models:/{name}@champion")
    recorded_auc = mlflow.get_run(version.run_id).data.metrics["roc_auc"]
    print(f"Model '{name}' version {version.version} (alias 'champion'), from run {version.run_id}")

    df = load_data(config["data"]["path"])
    X_train, X_test, y_train, y_test = split_data(
        df, test_size=config["split"]["test_size"], seed=config["split"]["seed"])
    # Give the model exactly the columns it was trained with, in the same order.
    y_prob = model.predict_proba(X_test[model.feature_names_in_])[:, 1]
    threshold = config["threshold"]

    auc = roc_auc_score(y_test, y_prob)
    print(f"ROC AUC now: {auc:.3f}   ROC AUC recorded in the run: {recorded_auc:.3f}")
    print("Same as recorded" if round(auc, 3) == round(recorded_auc, 3) else "DIFFERENT from recorded")

    print(f"\n{'group':10s} {'customers':>9s} {'actual_rate':>11s} {'mean_prob':>10s} {'recall':>7s} {'roc_auc':>8s}")
    report("all", y_test, y_prob, threshold)
    for code, label in [(1, "male"), (2, "female")]:
        in_group = (X_test["SEX"] == code).to_numpy()
        report(label, y_test[in_group], y_prob[in_group], threshold)
    age_group = pd.cut(X_test["AGE"], bins=[20, 29, 39, 49, 59, 79],
                       labels=["21-29", "30-39", "40-49", "50-59", "60-79"])
    for label in age_group.cat.categories:
        in_group = (age_group == label).to_numpy()
        report(f"age {label}", y_test[in_group], y_prob[in_group], threshold)


if __name__ == "__main__":
    main()
