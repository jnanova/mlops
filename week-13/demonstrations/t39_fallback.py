"""T39 demonstration: how good is a simple rule as the degraded mode (fallback) of our service?

Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls" and the file
model.joblib of the project's folder export/ (Lab 7). It uses the same split as train.py (80/20, stratified,
seed 42). The rule uses only PAY_0, the repayment status of the last month (2 = two months late).
"""
import pandas as pd
import joblib
from sklearn.metrics import precision_score, recall_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "default"])
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
model = joblib.load("model.joblib")
prob = model.predict_proba(X_test.drop(columns=["SEX"]))[:, 1]
y_test = y_test.to_numpy()

print(f"Test customers: {len(y_test)}, of whom {y_test.sum()} defaulted")
print(f"{'Who is called':38s} {'called':>7s} {'share':>6s} {'precision':>9s} {'recall':>7s}")
cases = [("model: probability 0.5 or more", prob >= 0.5)]
for k in [1, 2]:
    cases.append((f"rule: PAY_0 is {k} or more", (X_test["PAY_0"] >= k).to_numpy()))
for name, called in cases:
    print(f"{name:38s} {called.sum():7d} {called.mean():6.1%} {precision_score(y_test, called):9.3f} "
          f"{recall_score(y_test, called):7.3f}")
both = (prob >= 0.5) & (X_test["PAY_0"] >= 2).to_numpy()
rule = (X_test["PAY_0"] >= 2).to_numpy()
print(f"Customers called by the rule PAY_0 >= 2 who are also called by the model: {both.sum()} of {rule.sum()}")
