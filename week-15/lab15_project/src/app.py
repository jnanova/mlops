"""A web service that gives the probability of default for one customer.

It loads the champion model that src/export_model.py exported to the folder export/, once,
when it starts (Lab 7). It checks every customer against the allowed ranges in input_schema.json,
offers a form for branch officers at /form, and writes one line per prediction to logs/predictions.jsonl.
Each answer of /health and each line of the logs names the copy of the service that wrote it (Lab 8)
and the Git commit of the code that the image was built from (Lab 9).
Start it (from the project folder) with Flask's development server:  python src/app.py
or with gunicorn:  gunicorn --bind 127.0.0.1:8000 --pythonpath src app:app
"""
import hashlib
import json
import os
import socket
import threading
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
import yaml
from flask import Flask, jsonify, render_template, request

from checks import check_customer

with open("config.yaml") as f:
    config = yaml.safe_load(f)
THRESHOLD = config["threshold"]

# The model exported by src/export_model.py. Check its checksum before loading it.
with open("export/model_info.json") as f:
    MODEL_INFO = json.load(f)
MODEL_FILE = Path("export") / MODEL_INFO["model_file"]
if hashlib.sha256(MODEL_FILE.read_bytes()).hexdigest() != MODEL_INFO["sha256"]:
    raise RuntimeError(f"{MODEL_FILE} does not match export/model_info.json. Run: python src/export_model.py")
MODEL_NAME = MODEL_INFO["name"]
MODEL_VERSION = MODEL_INFO["version"]
model = joblib.load(MODEL_FILE)
INPUTS = list(model.feature_names_in_)

# The allowed ranges must be for exactly the model's inputs, in the same order.
with open("input_schema.json") as f:
    SCHEMA = json.load(f)
if list(SCHEMA) != INPUTS:
    raise RuntimeError("input_schema.json does not match the model's inputs. Run: python src/make_schema.py")

# The invented example customer, shown in the empty form.
with open("examples/customer.json") as f:
    EXAMPLE = json.load(f)

# The name of this copy of the service (Lab 8): the environment variable INSTANCE_NAME if it is set,
# otherwise the name of the computer. Inside a container, the computer name is the start of the container's ID.
INSTANCE = os.environ.get("INSTANCE_NAME", socket.gethostname())

# The Git commit of the code (Lab 9). The image sets the environment variable GIT_COMMIT to the value
# given with "docker build --build-arg GIT_COMMIT=...". The first 7 characters are enough to find
# the commit, as in the output of "git log --oneline".
COMMIT = os.environ.get("GIT_COMMIT", "unknown")[:7]

LOG_FILE = Path("logs/predictions.jsonl")
REFUSED_LOG_FILE = Path("logs/refused.jsonl")
LOG_FILE.parent.mkdir(exist_ok=True)
log_lock = threading.Lock()

print(f"Loaded model '{MODEL_NAME}' version {MODEL_VERSION} with {len(INPUTS)} inputs. "
      f"Instance: {INSTANCE}. Commit: {COMMIT}")

app = Flask(__name__)


def predict_one(customer, source):
    """Predict for one customer whose data has been checked, and write one line to the log."""
    row = pd.DataFrame([customer])[INPUTS]
    probability = float(model.predict_proba(row)[0, 1])
    result = {
        "probability_of_default": round(probability, 4),
        "predicted_default": probability >= THRESHOLD,
        "threshold": THRESHOLD,
        "model_version": MODEL_VERSION,
    }
    record = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": source,
        "instance": INSTANCE,
        "commit": COMMIT,
        "model_version": MODEL_VERSION,
        "inputs": {name: customer[name] for name in INPUTS},
        "probability_of_default": result["probability_of_default"],
        "predicted_default": result["predicted_default"],
    }
    with log_lock:
        with open(LOG_FILE, "a") as f:
            f.write(json.dumps(record) + "\n")
    return result


def log_refused(problems, source):
    """Write one line to the log of refused requests: the time, the source and the problems (not the inputs)."""
    record = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": source,
        "instance": INSTANCE,
        "commit": COMMIT,
        "model_version": MODEL_VERSION,
        "problems": problems,
    }
    with log_lock:
        with open(REFUSED_LOG_FILE, "a") as f:
            f.write(json.dumps(record) + "\n")


def to_number(text):
    """Turn the text of a form field into a whole number if it is one; otherwise keep the text."""
    try:
        return int(text)
    except ValueError:
        return text


@app.route("/")
def home():
    return "Credit default service. Use GET /health, GET /model-info, POST /predict, or open /form in a browser.\n"


@app.route("/health")
def health():
    return jsonify(status="ok", model=MODEL_NAME, model_version=MODEL_VERSION, instance=INSTANCE, commit=COMMIT)


@app.route("/model-info")
def model_info():
    return jsonify(model=MODEL_NAME, model_version=MODEL_VERSION, inputs=INPUTS, threshold=THRESHOLD)


@app.route("/predict", methods=["POST"])
def predict():
    customer = request.get_json(silent=True)
    if not isinstance(customer, dict):
        return jsonify(error="Send one customer as a JSON object."), 400
    problems = check_customer(customer, SCHEMA)
    if problems:
        log_refused(problems, "api")
        return jsonify(error="Some inputs are not valid.", problems=problems), 400
    return jsonify(predict_one(customer, "api"))


@app.route("/form", methods=["GET", "POST"])
def form():
    if request.method == "GET":
        return render_template("form.html", inputs=INPUTS, schema=SCHEMA, values=EXAMPLE,
                               version=MODEL_VERSION, problems={}, result=None)
    values = {name: request.form.get(name, "").strip() for name in INPUTS}
    customer = {name: to_number(text) for name, text in values.items() if text != ""}
    problems = check_customer(customer, SCHEMA)
    if problems:
        log_refused(problems, "form")
        return render_template("form.html", inputs=INPUTS, schema=SCHEMA, values=values,
                               version=MODEL_VERSION, problems=problems, result=None), 400
    result = predict_one(customer, "form")
    return render_template("form.html", inputs=INPUTS, schema=SCHEMA, values=values,
                           version=MODEL_VERSION, problems={}, result=result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
