"""T10 demonstration: the three points of view on monitoring, on the credit card data.

Run in a folder that contains "default of credit card clients.xls", in the Lab 3 environment.
"""
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import precision_score, roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

# The Lab 3 champion: gradient boosting with small trees, without SEX.
model = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100,
                                       max_leaf_nodes=7, random_state=42)
model.fit(X_train, y_train)
prob = model.predict_proba(X_test)[:, 1]

# 1. Data scientist's view. Suppose that next month's requests come mostly from
#    young customers (for example, after a campaign for students). We imitate this
#    with the test customers aged 21 to 29.
new_month = (X_test["AGE"] <= 29).to_numpy()
print("1a. Input drift check (possible at once: needs only the inputs)")
print(f"    {'':22s} {'training data':>14s} {'new month':>10s}")
print(f"    {'customers':22s} {len(X_train):14d} {new_month.sum():10d}")
print(f"    {'mean AGE':22s} {X_train['AGE'].mean():14.1f} {X_test['AGE'][new_month].mean():10.1f}")
print(f"    {'mean LIMIT_BAL':22s} {X_train['LIMIT_BAL'].mean():14,.0f} {X_test['LIMIT_BAL'][new_month].mean():10,.0f}")
print(f"    {'share with PAY_0 >= 1':22s} {(X_train['PAY_0'] >= 1).mean():14.3f} {(X_test['PAY_0'][new_month] >= 1).mean():10.3f}")
print()
print("1b. Ground truth check (possible only when the outcomes are known, a month later)")
print(f"    {'':22s} {'all test':>14s} {'new month':>10s}")
print(f"    {'actual default rate':22s} {y_test.mean():14.3f} {y_test[new_month].mean():10.3f}")
print(f"    {'mean predicted prob.':22s} {prob.mean():14.3f} {prob[new_month].mean():10.3f}")
print(f"    {'ROC AUC':22s} {roc_auc_score(y_test, prob):14.3f} {roc_auc_score(y_test[new_month], prob[new_month]):10.3f}")
print()

# 2. Business view: what does the model add to a simple rule that a credit
#    officer could apply without any model? For each rule, the model calls the
#    same number of customers: those with the highest predicted probabilities.
order = pd.Series(prob).rank(ascending=False, method="first").to_numpy()
print("2. Rules against the model, with the same number of calls (test set)")
print(f"    {'':26s} {'calls':>5s} {'defaulters reached':>18s} {'precision':>9s}")
for name, rule in [("rule A: PAY_0 >= 1", X_test["PAY_0"] >= 1),
                   ("rule B: PAY_0 >= 2", X_test["PAY_0"] >= 2)]:
    rule = rule.to_numpy()
    top = order <= rule.sum()
    for label, flag in [(name, rule), ("model, same number", top)]:
        print(f"    {label:26s} {flag.sum():5d} {y_test[flag].sum():18d} {precision_score(y_test, flag):9.3f}")
