# T2 demonstration: the same code trained on different data gives a different model.
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# Read the data. The real column names are on the second row of the file (header=1).
df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
features = [c for c in df.columns if c not in ("ID", "default")]

# Two different sets of training data
data_a = df[df["LIMIT_BAL"] < 100000]    # customers with a credit limit below 100,000
data_b = df[df["LIMIT_BAL"] >= 200000]   # customers with a credit limit of 200,000 or more

# One customer to score: the customer with ID 1
customer = df[df["ID"] == 1][features]

for name, data in [("Model A", data_a), ("Model B", data_b)]:
    # Exactly the same code is used to build both models
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(data[features], data["default"])
    probability = model.predict_proba(customer)[0, 1]
    decision = "default" if probability >= 0.5 else "no default"
    print(f"{name}: trained on {len(data)} rows, "
          f"probability of default = {probability:.3f}, decision = {decision}")
