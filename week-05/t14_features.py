"""T14 demonstration: two engineered features, one-hot encoding and impact coding on the credit data.

Run in a folder that contains "default of credit card clients.xls", in the Lab 3 environment.
"""
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

BILLS = [f"BILL_AMT{i}" for i in range(1, 7)]
PAYS = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]


def add_features(data):
    """Return a copy of the data with two engineered features added."""
    data = data.copy()
    # Combination: the average bill of the six months, as a share of the credit limit.
    data["avg_bill_to_limit"] = data[BILLS].mean(axis=1) / data["LIMIT_BAL"]
    # Derivative: in how many of the six months was the customer at least one month late?
    data["months_late"] = (data[PAYS] >= 1).sum(axis=1)
    return data


def make_lr():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))


def make_gb():
    return HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100,
                                          max_leaf_nodes=7, random_state=42)


def test_auc(model, train, test):
    model.fit(train, y_train)
    return roc_auc_score(y_test, model.predict_proba(test)[:, 1])


# 1. The two new features for the first three training customers.
Xf_train, Xf_test = add_features(X_train), add_features(X_test)
print("1. Two engineered features (first three training customers)")
print(Xf_train[["LIMIT_BAL", "BILL_AMT1", "BILL_AMT6", "avg_bill_to_limit", "PAY_0", "PAY_2",
                "months_late"]].head(3).round(3).to_string())
print(f"   avg_bill_to_limit in the training data: min {Xf_train['avg_bill_to_limit'].min():.3f}, "
      f"max {Xf_train['avg_bill_to_limit'].max():.3f}")
print("   Default rate by months_late (training data):")
rates = y_train.groupby(Xf_train["months_late"]).agg(["count", "mean"])
for months, row in rates.iterrows():
    print(f"   late in {months} of 6 months: {int(row['count']):6d} customers, default rate {row['mean']:.3f}")

# 2. Do the features help? Test ROC AUC with 22 inputs and with 24 inputs.
print("\n2. Test ROC AUC                       22 inputs   with the 2 new features")
print(f"   logistic regression                {test_auc(make_lr(), X_train, X_test):9.3f}"
      f"   {test_auc(make_lr(), Xf_train, Xf_test):9.3f}")
print(f"   gradient boosting (small trees)    {test_auc(make_gb(), X_train, X_test):9.3f}"
      f"   {test_auc(make_gb(), Xf_train, Xf_test):9.3f}")

# 3. One-hot encoding of EDUCATION and MARRIAGE.
encoder = OneHotEncoder(handle_unknown="error", sparse_output=False)
encoder.fit(X_train[["EDUCATION", "MARRIAGE"]])
print("\n3. One-hot encoding: new columns made from EDUCATION and MARRIAGE")
print("   " + ", ".join(encoder.get_feature_names_out()))
print("   EDUCATION = 2, MARRIAGE = 1 becomes:",
      encoder.transform(pd.DataFrame({"EDUCATION": [2], "MARRIAGE": [1]})).astype(int).tolist()[0])
try:
    encoder.transform(pd.DataFrame({"EDUCATION": [7], "MARRIAGE": [1]}))
except ValueError as error:
    print(f"   EDUCATION = 7 (never seen in training): ValueError: {str(error).splitlines()[0]}")

# 4. Impact coding of EDUCATION: replace each code by its default rate in the training data.
impact = y_train.groupby(X_train["EDUCATION"]).agg(["count", "mean"])
print("\n4. Impact coding of EDUCATION (computed on the training data only)")
for code, row in impact.iterrows():
    print(f"   EDUCATION {code}: {int(row['count']):6d} customers -> {row['mean']:.3f}")
first = X_test["EDUCATION"].iloc[0]
print(f"   The first test customer has EDUCATION {first}; its impact-coded value is {impact['mean'][first]:.3f}")
