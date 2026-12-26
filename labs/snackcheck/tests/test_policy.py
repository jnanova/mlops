"""The verdict: one test for each rule of the decision table (Lecture 30), and the
special cases."""

import pytest

from snackcheck.model import Kind
from snackcheck.policy import POLICY_V1, POLICY_V2, Verdict, decide


@pytest.mark.parametrize(
    "rule, kind, nutrients, verdict",
    [
        ("R1", Kind.FOOD, {}, Verdict.ALLOW),
        ("R2", Kind.FOOD, {"salt": 2.0}, Verdict.LIMIT),
        ("R3", Kind.FOOD, {"salt": 2.0, "fat": 20.0}, Verdict.REFUSE),
        ("R4", Kind.DRINK, {"sugars": 12.0}, Verdict.REFUSE),
        ("R5", Kind.DRINK, {}, Verdict.ALLOW),
        ("R6", Kind.DRINK, {"saturated_fat": 3.0}, Verdict.LIMIT),
        ("R7", Kind.DRINK, {"saturated_fat": 3.0, "fat": 9.0}, Verdict.REFUSE),
    ],
)
def test_decision_table(make_product, rule, kind, nutrients, verdict):
    assert decide(make_product(kind=kind, **nutrients)).verdict is verdict, rule


def test_sugary_food_is_only_limited(make_product):
    assert decide(make_product(sugars=30.0)).verdict is Verdict.LIMIT


def test_missing_nutrient_refuses_and_says_which(make_product):
    d = decide(make_product(salt=None))
    assert d.verdict is Verdict.REFUSE
    assert d.reasons == ("label does not give salt",)


def test_unknown_kind_without_a_model_goes_to_review(make_product):
    assert decide(make_product(kind=None)).verdict is Verdict.REVIEW


def test_unknown_kind_uses_a_sure_guess(make_product):
    d = decide(
        make_product(kind=None, sugars=12.0), guess=lambda name: (Kind.DRINK, 0.97)
    )
    assert (d.verdict, d.kind, d.kind_guessed) == (Verdict.REFUSE, Kind.DRINK, True)


def test_an_unsure_guess_goes_to_review(make_product):
    d = decide(make_product(kind=None), guess=lambda name: (Kind.DRINK, 0.6))
    assert d.verdict is Verdict.REVIEW
    assert "0.60 sure" in d.reasons[0]


def test_policy_2_refuses_a_drink_policy_1_allows(make_product):
    drink = make_product(kind=Kind.DRINK, sugars=6.0)
    assert decide(drink, POLICY_V1).verdict is Verdict.ALLOW
    assert decide(drink, POLICY_V2).verdict is Verdict.REFUSE


def test_policy_2_counts_a_large_portion(make_product):
    big = make_product(
        salt=1.2, serving=200.0
    )  # 1.2 g per 100 g is medium; 2.4 g per portion
    assert decide(big, POLICY_V1).verdict is Verdict.ALLOW
    d = decide(big, POLICY_V2)
    assert d.verdict is Verdict.LIMIT
    assert d.reasons == ("salt high per portion of 200 g",)


@pytest.mark.parametrize(
    "salt, warnings", [(0.2, ()), (0.9, ("salt medium",)), (1.8, ("salt high",))]
)
def test_salt_warning(make_product, salt, warnings):
    assert decide(make_product(salt=salt)).warnings == warnings


def test_every_decision_records_its_policy(make_product):
    assert decide(make_product(), POLICY_V2).policy == "Canteen policy v2"
