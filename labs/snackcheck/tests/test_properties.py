"""Properties that must hold for every input, checked by Hypothesis on many generated
inputs (Lecture 33)."""

from hypothesis import given, settings
from hypothesis import strategies as st

from snackcheck.model import Kind, Nutrients, Product
from snackcheck.policy import POLICY_V1, Verdict, decide
from snackcheck.thresholds import FOOD, Level, level

grams = st.floats(min_value=0.0, max_value=100.0, allow_nan=False)
ORDER = {Verdict.ALLOW: 0, Verdict.LIMIT: 1, Verdict.REFUSE: 2}


def product(kind, fat, sat, sugars, salt):
    return Product("1", "p", "b", kind, Nutrients(fat, sat, sugars, salt))


@settings(derandomize=True)
@given(grams, grams)
def test_level_never_falls_when_the_value_rises(a, b):
    low, high = FOOD["salt"]
    lo, hi = min(a, b), max(a, b)
    assert level(lo, low, high).value <= level(hi, low, high).value


@settings(derandomize=True)
@given(st.sampled_from(list(Kind)), grams, grams, grams, grams, grams)
def test_more_sugar_never_gives_a_kinder_verdict(kind, fat, sat, sugars, salt, extra):
    before = decide(product(kind, fat, sat, sugars, salt), POLICY_V1)
    after = decide(product(kind, fat, sat, min(100.0, sugars + extra), salt), POLICY_V1)
    assert ORDER[after.verdict] >= ORDER[before.verdict]


@settings(derandomize=True)
@given(st.sampled_from(list(Kind)), grams, grams, grams, grams)
def test_every_high_level_is_given_as_a_reason(kind, fat, sat, sugars, salt):
    p = product(kind, fat, sat, sugars, salt)
    d = decide(p, POLICY_V1)
    highs = [
        n
        for n in ("fat", "saturated_fat", "sugars", "salt")
        if level(p.nutrients.get(n), *POLICY_V1.thresholds[kind][n]) is Level.HIGH
    ]
    assert all(any(r.startswith(n + " high") for r in d.reasons) for n in highs)
