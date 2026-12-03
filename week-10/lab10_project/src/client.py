"""Send five test customers to the web service, and check its answers against the model itself.

Start the service first, in another terminal:  python src/app.py
Usage (from the project folder):  python src/client.py
"""
import mlflow
import mlflow.sklearn
import requests
import yaml

from data import load_data, split_data

URL = "http://127.0.0.1:8000"

with open("config.yaml") as f:
    config = yaml.safe_load(f)

# 1. Ask the service whether it is running, and which model version it uses.
health = requests.get(f"{URL}/health", timeout=10).json()
print("Service health:", health)

# 2. The first five customers of the test set (all 23 input columns, including SEX).
df = load_data(config["data"]["path"])
X_train, X_test, y_train, y_test = split_data(
    df, test_size=config["split"]["test_size"], seed=config["split"]["seed"])
customers = X_test.head(5)

# 3. Load the same model version here, and compute the probabilities directly.
mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
name = config["mlflow"]["registered_model"]
model = mlflow.sklearn.load_model(f"models:/{name}/{health['model_version']}")
direct = model.predict_proba(customers[model.feature_names_in_])[:, 1]

# 4. Send each customer to the service, and compare its answer with the direct result.
print(f"\n{'customer':>8s} {'service':>8s} {'direct':>8s} {'same':>5s} {'predicted_default':>17s} {'actual':>6s}")
for i in range(len(customers)):
    answer = requests.post(f"{URL}/predict", json=customers.iloc[i].to_dict(), timeout=10).json()
    same = answer["probability_of_default"] == round(float(direct[i]), 4)
    print(f"{i + 1:8d} {answer['probability_of_default']:8.4f} {direct[i]:8.4f} {str(same):>5s} "
          f"{str(answer['predicted_default']):>17s} {y_test.iloc[i]:6d}")
