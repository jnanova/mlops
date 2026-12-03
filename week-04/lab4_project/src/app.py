"""A web service that gives the probability of default for one customer.

It loads the model with the alias "champion" from the MLflow Model Registry once, when it starts.
Start it (from the project folder):  python src/app.py
"""
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from flask import Flask, jsonify, request
from mlflow import MlflowClient

with open("config.yaml") as f:
    config = yaml.safe_load(f)
mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
MODEL_NAME = config["mlflow"]["registered_model"]
THRESHOLD = config["threshold"]

# Find the version that has the alias "champion", and load exactly that version.
MODEL_VERSION = MlflowClient().get_model_version_by_alias(MODEL_NAME, "champion").version
model = mlflow.sklearn.load_model(f"models:/{MODEL_NAME}/{MODEL_VERSION}")
INPUTS = list(model.feature_names_in_)
print(f"Loaded model '{MODEL_NAME}' version {MODEL_VERSION} with {len(INPUTS)} inputs.")

app = Flask(__name__)


@app.route("/")
def home():
    return "Credit default service. Use GET /health or POST /predict.\n"


@app.route("/health")
def health():
    return jsonify(status="ok", model=MODEL_NAME, model_version=MODEL_VERSION)


@app.route("/predict", methods=["POST"])
def predict():
    customer = request.get_json(silent=True)
    if not isinstance(customer, dict):
        return jsonify(error="Send one customer as a JSON object."), 400
    missing = [name for name in INPUTS if name not in customer]
    if missing:
        return jsonify(error="Some inputs are missing.", missing=missing), 400

    row = pd.DataFrame([customer])[INPUTS]
    probability = float(model.predict_proba(row)[0, 1])
    return jsonify(
        probability_of_default=round(probability, 4),
        predicted_default=probability >= THRESHOLD,
        threshold=THRESHOLD,
        model_version=MODEL_VERSION,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
