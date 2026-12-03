# T28 demonstration: (1) scores at different stages, imitated by the inputs a model may use;
# (2) what our target says, compared with the payment history. Run with the Lab 3 environment.
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])          # the champion's 22 inputs
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

PAYS = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
FORM = ["EDUCATION", "MARRIAGE", "AGE"]
input_sets = {
    "A. application form only": FORM,
    "B. form + credit limit": FORM + ["LIMIT_BAL"],
    "C. form + repayment status": FORM + PAYS,
    "D. all 22 inputs (champion)": list(X.columns),
}
print("Part 1: the champion's settings trained with four sets of inputs")
print(f"{'inputs':30s} {'number':>6s} {'ROC AUC':>7s} {'recall':>6s} {'flagged':>7s} {'highest prob.':>13s} "
      f"{'rate in riskiest 600':>20s}")
for name, columns in input_sets.items():
    model = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
    model.fit(X_train[columns], y_train)
    prob = model.predict_proba(X_test[columns])[:, 1]
    flag = prob >= 0.5
    riskiest = np.argsort(-prob, kind="stable")[:600]     # the 600 test customers (10%) with the highest probability
    print(f"{name:30s} {len(columns):6d} {roc_auc_score(y_test, prob):7.3f} {recall_score(y_test, flag):6.3f} "
          f"{flag.sum():7d} {prob.max():13.3f} {y_test.to_numpy()[riskiest].mean():20.3f}")

print("\nPart 2: the target and the repayment status of September (all 30,000 customers)")
status = df["PAY_0"].clip(upper=3)                       # 3 means "3 or more"
table = df.groupby(status)["default"].agg(customers="count", defaults="sum", rate="mean")
table.index = [f"{s}" if s < 3 else "3 or more" for s in table.index]
table.index.name = "PAY_0"
print(table.round(3).to_string())
bad = df["default"] == 1
late_sept = df["PAY_0"] >= 1
never_late = (df[PAYS] >= 1).sum(axis=1) == 0
print(f"\nCustomers with default = 1: {bad.sum()}")
for text, group in [("late in September (PAY_0 >= 1)", late_sept), ("never late in the six months", never_late)]:
    print(f"  {text:32s} {(bad & group).sum():5d} ({(bad & group).sum() / bad.sum():.1%})")
late3 = df["PAY_0"] >= 3
print(f"Customers 3 or more months late in September: {late3.sum()}; with default = 0: {(late3 & ~bad).sum()}")

print("\nPart 3: does the history follow the documented codes?")
print("Customers who 'paid duly' (-1) in one month and were 'two months late' (2) in the next month:")
months = ["April", "May", "June", "July", "August", "September"]
history = PAYS[::-1]                                     # PAY_6 (April) ... PAY_0 (September)
for i in range(5):
    count = ((df[history[i]] == -1) & (df[history[i + 1]] == 2)).sum()
    print(f"  {months[i]:9s} -> {months[i + 1]:9s} ({history[i]} -> {history[i + 1]}): {count}")
print("Customers with the code 1 ('one month late'), by month:")
print("  " + ", ".join(f"{m} {(df[p] == 1).sum()}" for m, p in zip(months, history)))
