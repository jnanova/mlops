"""Unit tests for check_customer (src/checks.py). They need no model and no data file."""
import json

import pytest

from checks import check_customer

with open("input_schema.json") as f:
    SCHEMA = json.load(f)
with open("examples/customer.json") as f:
    EXAMPLE = json.load(f)


def changed(**changes):
    """A copy of the example customer, with some inputs changed."""
    customer = dict(EXAMPLE)
    customer.update(changes)
    return customer


def test_example_customer_has_no_problems():
    assert check_customer(EXAMPLE, SCHEMA) == {}


def test_text_is_refused():
    problems = check_customer(changed(AGE="thirty-five"), SCHEMA)
    assert problems == {"AGE": "must be a whole number"}


def test_negative_credit_limit_is_refused():
    problems = check_customer(changed(LIMIT_BAL=-50000), SCHEMA)
    assert problems == {"LIMIT_BAL": "must be from 10000 to 1000000"}


@pytest.mark.parametrize("age", [-1, 0, 20, 76, 150])
def test_age_outside_the_training_range_is_refused(age):
    problems = check_customer(changed(AGE=age), SCHEMA)
    assert problems == {"AGE": "must be from 21 to 75"}


@pytest.mark.parametrize("age", [21, 35, 75])
def test_age_inside_the_training_range_is_accepted(age):
    assert check_customer(changed(AGE=age), SCHEMA) == {}


def test_decimal_number_is_refused():
    assert check_customer(changed(AGE=35.0), SCHEMA) == {"AGE": "must be a whole number"}


def test_true_is_refused():
    assert check_customer(changed(AGE=True), SCHEMA) == {"AGE": "must be a whole number"}


def test_missing_input_is_reported():
    customer = changed()
    del customer["AGE"]
    assert check_customer(customer, SCHEMA) == {"AGE": "missing"}


def test_every_problem_is_reported():
    problems = check_customer(changed(EDUCATION=7, PAY_0="late"), SCHEMA)
    assert problems == {"EDUCATION": "must be from 0 to 6", "PAY_0": "must be a whole number"}
