"""Tests of the machine learning component (Lecture 34): against a baseline, on slices,
and behavioural tests.

The behavioural tests marked xfail record weaknesses that are known and accepted for
now; if one of them starts to pass after a change, pytest reports it (XPASS), and the
mark can be removed.
"""

import pytest

from snackcheck.kind_model import KindModel, split
from snackcheck.model import Kind

pytestmark = pytest.mark.ml


@pytest.fixture(scope="module")
def model_and_test(products):
    train, test = split(products)
    return KindModel.train(train), test


def accuracy(model, items):
    return sum(model.guess(p.name)[0] is p.kind for p in items) / len(items)


def test_better_than_always_saying_food(model_and_test):
    model, test = model_and_test
    baseline = sum(p.kind is Kind.FOOD for p in test) / len(test)
    assert accuracy(model, test) >= baseline + 0.05


def test_drinks_are_not_neglected(model_and_test):
    model, test = model_and_test
    drinks = [p for p in test if p.kind is Kind.DRINK]
    assert accuracy(model, drinks) >= 0.70  # recall on the slice of drinks


@pytest.mark.parametrize(
    "name", ["Mango drink", "Toned milk", "Orange juice 1 litre", "Lemon soda"]
)
def test_minimum_functionality_drinks(model_and_test, name):
    assert model_and_test[0].guess(name)[0] is Kind.DRINK


@pytest.mark.parametrize(
    "name", ["Potato chips", "Glucose biscuits", "Instant noodles", "Mango pickle"]
)
def test_minimum_functionality_foods(model_and_test, name):
    assert model_and_test[0].guess(name)[0] is Kind.FOOD


@pytest.mark.parametrize(
    "a, b",
    [
        ("Maaza mango drink", "Frooti mango drink"),
        ("Amul toned milk", "Nandini toned milk"),
    ],
)
def test_invariance_to_the_brand(model_and_test, a, b):
    model = model_and_test[0]
    assert model.guess(a)[0] is model.guess(b)[0]


@pytest.mark.parametrize("name", ["Mango", "Lemon", "Rose"])
def test_direction_adding_drink_raises_the_probability(model_and_test, name):
    model = model_and_test[0]
    assert model.p_drink(name + " drink") > model.p_drink(name)


@pytest.mark.xfail(reason="known weakness: 'milk' in a food's name", strict=True)
def test_milk_chocolate_is_food(model_and_test):
    assert model_and_test[0].guess("Milk chocolate")[0] is Kind.FOOD


@pytest.mark.xfail(
    reason="known weakness: Indian names of drinks that are rare in the data",
    strict=True,
)
def test_chaas_is_a_drink(model_and_test):
    assert model_and_test[0].guess("Masala chaas")[0] is Kind.DRINK
