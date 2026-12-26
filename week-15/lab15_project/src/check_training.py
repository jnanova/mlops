"""The training check of continuous integration (Lab 11).

Train the settings of the champion again, on the same data, split and inputs as train.py (Lab 3), and
compare the new model with the model in export/ (Lab 7), which the service and its image use.
The check passes when:
  1. the new model meets the acceptance thresholds of the tests of Lab 6 (ROC AUC and recall), and
  2. the new model gives the same probabilities as export/model.joblib to all the test customers,
     which shows that the exported model can be made again from the code and the data in Git.
Run it (from the project folder):  python src/check_training.py
"""
import sys

import joblib
import yaml
from sklearn.metrics import recall_score, roc_auc_score

from data import load_data, split_data
from train import build_model

SETTINGS_FILE = "model_settings/gradient_boosting_small.yaml"   # the settings of the champion (Lab 3)
MIN_ROC_AUC = 0.77      # the same thresholds as tests/test_model.py (Lab 6)
MIN_RECALL = 0.35
MAX_DIFFERENCE = 1e-6   # the largest difference allowed between two probabilities

with open("config.yaml") as f:
    config = yaml.safe_load(f)
with open(SETTINGS_FILE) as f:
    settings = yaml.safe_load(f)

df = load_data(config["data"]["path"])
X_train, X_test, y_train, y_test = split_data(
    df, test_size=config["split"]["test_size"], seed=config["split"]["seed"])
X_train = X_train.drop(columns=config["exclude_columns"])
X_test = X_test.drop(columns=config["exclude_columns"])

print(f"Training again with {SETTINGS_FILE} on {len(X_train)} customers ...")
model = build_model(settings["model"], settings["params"])
model.fit(X_train, y_train)
new_prob = model.predict_proba(X_test)[:, 1]

exported = joblib.load("export/model.joblib")
old_prob = exported.predict_proba(X_test)[:, 1]

roc_auc = roc_auc_score(y_test, new_prob)
recall = recall_score(y_test, new_prob >= config["threshold"])
difference = abs(new_prob - old_prob).max()

print(f"Test customers:         {len(X_test)}")
print(f"ROC AUC:                {roc_auc:.3f} (must be at least {MIN_ROC_AUC})")
print(f"Recall:                 {recall:.3f} (must be at least {MIN_RECALL})")
print(f"Largest difference from export/model.joblib: {difference:.1e} (must be at most {MAX_DIFFERENCE:.0e})")

problems = []
if roc_auc < MIN_ROC_AUC:
    problems.append("the ROC AUC is too low")
if recall < MIN_RECALL:
    problems.append("the recall is too low")
if difference > MAX_DIFFERENCE:
    problems.append("the exported model is not the model that the code and the data make")
if problems:
    print("Training check FAILED: " + "; ".join(problems) + ".")
    sys.exit(1)
print("Training check passed.")
