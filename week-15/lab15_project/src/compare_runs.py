"""Print all runs of the MLflow experiment as a table, highest ROC AUC first.

Usage (from the project folder):  python src/compare_runs.py
"""
import mlflow
import yaml

with open("config.yaml") as f:
    config = yaml.safe_load(f)
mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])

runs = mlflow.search_runs(experiment_names=[config["mlflow"]["experiment"]],
                          order_by=["metrics.roc_auc DESC"])
table = runs[["run_id", "tags.mlflow.runName", "params.exclude_columns", "metrics.roc_auc",
              "metrics.precision", "metrics.recall", "metrics.train_seconds"]]
table.columns = ["run_id", "run_name", "excluded", "roc_auc", "precision", "recall", "train_seconds"]
print(table.round(3).to_string(index=False))
