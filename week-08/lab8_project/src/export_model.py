"""Export the champion model from the MLflow Model Registry into the folder export/ (Lab 7).

The web service, and its Docker image, load the model from export/, so they do not need
mlflow.db and mlruns/. Run this script again whenever another version becomes the champion.
Run it (from the project folder):  python src/export_model.py
"""
import hashlib
import json
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import yaml
from mlflow import MlflowClient

with open("config.yaml") as f:
    config = yaml.safe_load(f)
mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
name = config["mlflow"]["registered_model"]

# The version that has the alias "champion", loaded exactly as the service loaded it in Labs 4 to 6.
champion = MlflowClient().get_model_version_by_alias(name, "champion")
model = mlflow.sklearn.load_model(f"models:/{name}/{champion.version}")

folder = Path("export")
folder.mkdir(exist_ok=True)
model_file = folder / "model.joblib"
joblib.dump(model, model_file)
checksum = hashlib.sha256(model_file.read_bytes()).hexdigest()

# A description of the exported file: which model it is, where it came from, and its checksum.
info = {
    "name": name,
    "version": int(champion.version),
    "run_id": champion.run_id,
    "model_file": model_file.name,
    "sha256": checksum,
}
with open(folder / "model_info.json", "w") as f:
    json.dump(info, f, indent=2)
    f.write("\n")

print(f"Exported '{name}' version {info['version']} (run {champion.run_id}) to {folder}/")
print(f"{model_file}: {model_file.stat().st_size:,} bytes, SHA-256 {checksum}")
