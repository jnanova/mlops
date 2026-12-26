"""Send customers of the test set to the service, one request each, as a batch of requests (Lab 14).

Usage (from the project folder):
    python src/send_customers.py URL N [--young]
It sends N customers of the test set, chosen at random (always the same ones), to URL/predict.
With --young, it chooses only customers aged 21 to 29: a batch that differs from the training customers,
like the "new month" of T10 and batch B of T24.
"""
import argparse
import json
from datetime import datetime, timezone

import requests
import yaml

from data import load_data, split_data

parser = argparse.ArgumentParser(description="Send customers of the test set to the service.")
parser.add_argument("url", help="the address of the service, for example http://192.168.49.2:30080")
parser.add_argument("n", type=int, help="the number of customers")
parser.add_argument("--young", action="store_true", help="only customers aged 21 to 29")
args = parser.parse_args()

with open("config.yaml") as f:
    config = yaml.safe_load(f)
with open("input_schema.json") as f:
    INPUTS = list(json.load(f))
df = load_data(config["data"]["path"])
X_train, X_test, y_train, y_test = split_data(df, test_size=config["split"]["test_size"],
                                              seed=config["split"]["seed"])
customers = X_test[X_test["AGE"] <= 29] if args.young else X_test
customers = customers.sample(n=args.n, random_state=1)[INPUTS]

print(f"Start (UTC): {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
flagged, errors = 0, 0
for i in range(len(customers)):
    answer = requests.post(f"{args.url}/predict", json=customers.iloc[i].to_dict(), timeout=10)
    if answer.status_code == 200:
        flagged += answer.json()["predicted_default"]
    else:
        errors += 1
print(f"End (UTC):   {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
print(f"Sent {len(customers)} customers (mean age {customers['AGE'].mean():.1f}): "
      f"{len(customers) - errors} answers, {errors} errors, {flagged} flagged")
