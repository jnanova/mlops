"""T18 demonstration: four ways a deployed credit model can be misused or misbehave.

1. Probing: many what-if questions about one customer show which single change turns the
   decision from "default" into "no default".
2. A model can leak its training data: a nearest-neighbour model repeats the real outcome of
   every customer it was trained on.
3. Customers outside the domain of the model: each value is allowed, but the combination is
   new. An anomaly detector (local outlier factor) finds such customers.
4. Confidence: a band of probabilities near the threshold, and scores that are not probabilities.

Run in a folder that contains "default of credit card clients.xls" and the example customer
"customer.json" (from the project's examples/ folder), in the Lab 3 environment.
"""
import json

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier, LocalOutlierFactor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
with open("customer.json") as f:
    example = json.load(f)

champion = HistGradientBoostingClassifier(          # the settings of the Lab 3 champion
    learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42).fit(X_train, y_train)


def probability(model, customer):
    """The probability of default that the model gives one customer (a dictionary)."""
    return model.predict_proba(pd.DataFrame([customer])[X.columns])[0, 1]


print("1. Probing: change one input of the example customer at a time")
print(f"   example customer: probability {probability(champion, example):.4f} (default)")
questions = 0
for name in X.columns:
    if X_train[name].nunique() <= 11:                  # codes: try every value seen in training
        values = sorted(X_train[name].unique())
    else:                                               # amounts: try 11 values across the range
        values = sorted(set(X_train[name].quantile(np.linspace(0, 1, 11)).round().astype(int)))
    for value in values:
        customer = dict(example)
        customer[name] = int(value)
        p = probability(champion, customer)
        questions += 1
        if p < 0.5:
            print(f"   {name} {example[name]} -> {int(value)}: probability {p:.4f} (no default)")
print(f"   questions asked: {questions}")

print("\n2. How often the model's decision is the customer's real outcome")
nearest = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=1))
nearest.fit(X_train, y_train)
for label, model in [("nearest neighbour", nearest), ("champion's settings", champion)]:
    on_train = (model.predict(X_train) == y_train).mean()
    on_test = (model.predict(X_test) == y_test).mean()
    print(f"   {label:20s} training customers {on_train:.3f}   test customers {on_test:.3f}")

print("\n3. Customers outside the domain of the model")
detector = make_pipeline(
    StandardScaler(),
    LocalOutlierFactor(n_neighbors=20, novelty=True, contamination=0.01)).fit(X_train)
young = X_train[X_train["AGE"] <= 22]
print(f"   training customers aged 21 or 22: {len(young)}; "
      f"their highest credit limit: {young['LIMIT_BAL'].max():,}")
unusual = dict(example, AGE=21, LIMIT_BAL=1_000_000)
very_old = dict(example, AGE=150)
customers = [("example customer", example),
             ("example, AGE 21, LIMIT_BAL 1,000,000", unusual),
             ("example, AGE 150", very_old),
             ("test customer 3337", X_test.iloc[3336].to_dict())]
for label, customer in customers:
    row = pd.DataFrame([customer])[X.columns]
    outlier = detector.predict(row)[0] == -1
    print(f"   {label:38s} probability {probability(champion, customer):.4f}   "
          f"outlier: {'yes' if outlier else 'no'}")
share = (detector.predict(X_test) == -1).mean()
print(f"   share of the test customers that are outliers: {share:.3f}")

print("\n4. Confidence")
p = champion.predict_proba(X_test)[:, 1]
decision_right = (p >= 0.5) == (y_test == 1)
band = (p >= 0.35) & (p < 0.65)
print(f"   test customers with a probability from 0.35 to 0.65: {band.sum()} of {len(p)}")
print(f"   decisions that are right: inside this band {decision_right[band].mean():.3f}, "
      f"outside it {decision_right[~band].mean():.3f}")
balanced = HistGradientBoostingClassifier(
    learning_rate=0.1, max_iter=100, max_leaf_nodes=7, class_weight="balanced",
    random_state=42).fit(X_train, y_train)
p_balanced = balanced.predict_proba(X_test)[:, 1]
print("   score         champion's settings       class_weight=\"balanced\"")
print("   range       customers  actual rate       customers  actual rate")
for low, high in [(0.0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.0)]:
    line = f"   {low:.1f} to {high:.1f}"
    for scores in (p, p_balanced):
        group = (scores >= low) & ((scores < high) | (high == 1.0))   # 1.0 is in the last range
        line += f" {group.sum():11d} {y_test[group].mean():12.3f}    "
    print(line.rstrip())
print(f"   all customers: actual default rate {y_test.mean():.3f}; mean score: champion "
      f"{p.mean():.3f}, balanced {p_balanced.mean():.3f}")
