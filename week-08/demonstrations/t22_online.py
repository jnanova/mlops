"""T22 demonstration: a model that learns step by step (online learning) is not "stateless".

A logistic regression trained with stochastic gradient descent (SGDClassifier) can learn from one
batch of customers at a time (partial_fit), without starting again. Here the 24,000 training customers
are given to it in 12 batches of 2,000 (think of one batch for each month). Then the last batch is given
a second time: the model changes again, although the data is the same.
Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
"""
import json

import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
with open("customer.json") as f:                  # examples/customer.json of the project (Lab 4)
    customer = pd.DataFrame([json.load(f)])[X.columns]

scaler = StandardScaler().fit(X_train)            # the scaler is fitted once, on all training customers
Z_train, Z_test, Z_customer = scaler.transform(X_train), scaler.transform(X_test), scaler.transform(customer)
model = SGDClassifier(loss="log_loss", learning_rate="constant", eta0=0.001, random_state=42)
batches = np.array_split(np.arange(len(X_train)), 12)
print("after batch   ROC AUC on the 6,000 test customers   probability for examples/customer.json")
for i, rows in enumerate(batches, start=1):
    model.partial_fit(Z_train[rows], y_train.iloc[rows], classes=[0, 1])
    auc = roc_auc_score(y_test, model.predict_proba(Z_test)[:, 1])
    print(f"{i:>11}   {auc:>33.3f}   {model.predict_proba(Z_customer)[0, 1]:>38.4f}")
model.partial_fit(Z_train[batches[-1]], y_train.iloc[batches[-1]])
auc = roc_auc_score(y_test, model.predict_proba(Z_test)[:, 1])
print(f"{'12 again':>11}   {auc:>33.3f}   {model.predict_proba(Z_customer)[0, 1]:>38.4f}")
