# T29 demonstration: selection bias when a model decides who is accepted, and reweighting.
# We pretend that the bank's previous model (logistic regression) decided which customers were accepted,
# so that outcomes are known only for accepted customers. Run with the Lab 3 environment.
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# The previous model, and its rule: accept the 80% of applicants with the lowest probability.
previous = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)
cutoff = np.quantile(previous.predict_proba(X_train)[:, 1], 0.8)
accepted = previous.predict_proba(X_train)[:, 1] < cutoff
rejected_test = previous.predict_proba(X_test)[:, 1] >= cutoff     # test customers the rule would reject
# A test group: 10% of the rejected applicants, chosen at random, are accepted anyway.
rng = np.random.default_rng(42)
test_group = ~accepted & (rng.random(len(accepted)) < 0.10)
print(f"Cut-off of the previous model: {cutoff:.3f}")
print(f"Training customers: {len(y_train)}; accepted by the rule: {accepted.sum()} (default rate "
      f"{y_train[accepted].mean():.3f}); rejected: {(~accepted).sum()} (default rate {y_train[~accepted].mean():.3f})")
print(f"Test group (rejected, but accepted at random): {test_group.sum()} customers")
print(f"Test customers that the rule would reject: {rejected_test.sum()}\n")


def champion_settings():
    return HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)


weights = np.where(test_group, 1 / 0.10, 1.0)           # each test-group customer stands for 10 rejected applicants
cases = {
    "A. all applicants (not possible in a bank)": (np.ones(len(y_train), bool), None),
    "B. accepted customers only": (accepted, None),
    "C. accepted + test group, no weights": (accepted | test_group, None),
    "D. accepted + test group, weight 10": (accepted | test_group, weights),
}
print(f"{'trained on':44s} {'rows':>6s} {'AUC all':>7s} {'mean prob, rejected':>19s} {'actual, rejected':>16s} "
      f"{'AUC rejected':>12s}")
for name, (rows, w) in cases.items():
    model = champion_settings()
    model.fit(X_train[rows], y_train[rows], sample_weight=None if w is None else w[rows])
    prob = model.predict_proba(X_test)[:, 1]
    print(f"{name:44s} {rows.sum():6d} {roc_auc_score(y_test, prob):7.3f} {prob[rejected_test].mean():19.3f} "
          f"{y_test[rejected_test].mean():16.3f} {roc_auc_score(y_test[rejected_test], prob[rejected_test]):12.3f}")
