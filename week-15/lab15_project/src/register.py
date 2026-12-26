"""Register the model of one run in the MLflow Model Registry and give it the alias "champion".

Usage (from the project folder):  python src/register.py RUN_ID
"""
import sys

import mlflow
import yaml
from mlflow import MlflowClient


def main(run_id):
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
    name = config["mlflow"]["registered_model"]

    # The model saved by the run has its own ID (it starts with "m-").
    model_id = mlflow.get_run(run_id).outputs.model_outputs[0].model_id
    version = mlflow.register_model(f"models:/{model_id}", name)
    MlflowClient().set_registered_model_alias(name, "champion", version.version)
    print(f"Model '{name}' version {version.version} now has the alias 'champion'.")


if __name__ == "__main__":
    main(sys.argv[1])
