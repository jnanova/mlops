"""Tests for the champion model: a base case, missing and extreme values, and the test set.

They need the MLflow records (mlflow.db, mlruns/) and the data file.
"""
import json

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
import pytest
import yaml
from sklearn.metrics import recall_score, roc_auc_score

from data import load_data, split_data

with open("config.yaml") as f:
    CONFIG = yaml.safe_load(f)
with open("input_schema.json") as f:
    SCHEMA = json.load(f)
with open("examples/customer.json") as f:
    EXAMPLE = json.load(f)


@pytest.fixture(scope="module")
def model():
    """The champion model, loaded once for all the tests in this file."""
    mlflow.set_tracking_uri(CONFIG["mlflow"]["tracking_uri"])
    name = CONFIG["mlflow"]["registered_model"]
    return mlflow.sklearn.load_model(f"models:/{name}@champion")


@pytest.fixture(scope="module")
def test_set():
    """The test customers of Lab 3 (the same file, split and seed as train.py)."""
    df = load_data(CONFIG["data"]["path"])
    X_train, X_test, y_train, y_test = split_data(
        df, test_size=CONFIG["split"]["test_size"], seed=CONFIG["split"]["seed"])
    return X_test, y_test


def probabilities(model, customers):
    """The model's probabilities of default for a list of customers (dictionaries)."""
    rows = pd.DataFrame(customers)[model.feature_names_in_]
    return model.predict_proba(rows)[:, 1]


# 1. The base case: the example customer, whose answer we know.

def test_example_customer_gets_the_known_probability(model):
    assert probabilities(model, [EXAMPLE])[0] == pytest.approx(0.6667, abs=0.00005)


def test_paying_on_time_gives_a_lower_probability(model):
    late, on_time = probabilities(model, [EXAMPLE, dict(EXAMPLE, PAY_0=-1)])
    assert on_time < late


# 2. Datasets with missing and extreme values.

def test_a_missing_value_still_gives_a_probability(model):
    # 22 customers: in each one, one input is missing (NaN). The model does not refuse them,
    # which is why the service checks for missing inputs before it calls the model.
    customers = [dict(EXAMPLE, **{name: np.nan}) for name in SCHEMA]
    p = probabilities(model, customers)
    assert np.all((p >= 0) & (p <= 1))


def test_smallest_and_largest_allowed_values_give_probabilities(model):
    # 44 customers: each input set, in turn, to its smallest and its largest allowed value.
    customers = [dict(EXAMPLE, **{name: allowed[end]})
                 for name, allowed in SCHEMA.items() for end in ("min", "max")]
    p = probabilities(model, customers)
    assert len(p) == 44
    assert np.all((p >= 0) & (p <= 1))


def test_age_150_gets_the_same_probability_as_age_75(model):
    # A known weakness (Lab 5, B.1): the model treats every age above 75 like 75.
    age_75, age_150 = probabilities(model, [dict(EXAMPLE, AGE=75), dict(EXAMPLE, AGE=150)])
    assert age_150 == age_75


# 3. Statistical thresholds on the test set (the acceptance checks of T17).

def test_roc_auc_on_the_test_set_is_at_least_0_77(model, test_set):
    X_test, y_test = test_set
    p = model.predict_proba(X_test[model.feature_names_in_])[:, 1]
    assert roc_auc_score(y_test, p) >= 0.77


def test_recall_at_the_threshold_is_at_least_0_35(model, test_set):
    X_test, y_test = test_set
    p = model.predict_proba(X_test[model.feature_names_in_])[:, 1]
    assert recall_score(y_test, p >= CONFIG["threshold"]) >= 0.35


@pytest.mark.parametrize("sex", [1, 2])
def test_roc_auc_for_each_sex_is_at_least_0_75(model, test_set, sex):
    X_test, y_test = test_set
    in_group = (X_test["SEX"] == sex).to_numpy()
    p = model.predict_proba(X_test[model.feature_names_in_][in_group])[:, 1]
    assert roc_auc_score(y_test[in_group], p) >= 0.75
