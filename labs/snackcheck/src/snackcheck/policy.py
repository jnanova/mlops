"""The canteen policy and the decision for one product.

A Policy holds every number the canteen committee may change; decide() applies a policy
to a product. Version 1 is the committee's first policy; version 2 (adopted for the
second term) lowers the sugar limit of drinks and adds a rule for large portions. Old
decisions can always be explained, because every Decision records the policy that made
it.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum

from snackcheck.model import NUTRIENTS, Kind, Product
from snackcheck.thresholds import BY_KIND, DRINK, FOOD, Level, Thresholds, level


class Verdict(Enum):
    ALLOW = "allow"  # may be sold
    LIMIT = "limit"  # may be sold, but not displayed at the counter or advertised
    REFUSE = "refuse"  # may not be sold
    REVIEW = "review"  # a person must decide


Guess = Callable[
    [str], tuple[Kind, float]
]  # name -> (most likely kind, its probability)


@dataclass(frozen=True)
class Policy:
    name: str
    version: str
    thresholds: dict[Kind, Thresholds]
    refuse_sugary_drinks: bool = True  # a drink HIGH in sugars is refused
    limit_at: int = 1  # this many HIGH levels: LIMIT
    refuse_at: int = 2  # this many HIGH levels: REFUSE
    min_confidence: float = 0.9  # a guessed kind is used only if at least this sure
    portion_rule: bool = False  # HIGH also if a large portion gives too much
    portion_limits: dict[Kind, dict[str, float]] = field(default_factory=dict)
    large_portion: dict[Kind, float] = field(
        default_factory=dict
    )  # g or ml above which the rule applies


@dataclass(frozen=True)
class Decision:
    verdict: Verdict
    reasons: tuple[str, ...]
    kind: Kind | None
    kind_guessed: bool = False
    policy: str = ""
    warnings: tuple[str, ...] = ()


POLICY_V1 = Policy(name="Canteen policy", version="1", thresholds=BY_KIND)

POLICY_V2 = Policy(
    name="Canteen policy",
    version="2",
    thresholds={Kind.FOOD: FOOD, Kind.DRINK: {**DRINK, "sugars": (2.5, 5.0)}},
    portion_rule=True,
    portion_limits={
        Kind.FOOD: {"fat": 21.0, "saturated_fat": 6.0, "sugars": 27.0, "salt": 1.8},
        Kind.DRINK: {"fat": 10.5, "saturated_fat": 3.0, "sugars": 13.5, "salt": 0.9},
    },
    large_portion={Kind.FOOD: 100.0, Kind.DRINK: 150.0},
)

UNIT = {Kind.FOOD: "g", Kind.DRINK: "ml"}


def levels(product: Product, kind: Kind, policy: Policy) -> dict[str, Level]:
    """The level of each nutrient (all four must be given)."""
    out = {}
    for n in NUTRIENTS:
        value = product.nutrients.get(n)
        assert value is not None, "levels() needs all nutrients"
        low, high = policy.thresholds[kind][n]
        out[n] = level(value, low, high)
    return out


def high_nutrients(
    product: Product, kind: Kind, policy: Policy
) -> tuple[list[str], list[str]]:
    """The nutrients that are HIGH, per 100 g (or ml) or per large portion, and why."""
    lv = levels(product, kind, policy)
    unit = UNIT[kind]
    highs, reasons = [], []
    for n in NUTRIENTS:
        if lv[n] is Level.HIGH:
            limit = policy.thresholds[kind][n][1]
            value = product.nutrients.get(n)
            highs.append(n)
            reasons.append(f"{n} high: {value} g per 100 {unit} (above {limit})")
    serving = product.serving
    if policy.portion_rule and serving and serving > policy.large_portion[kind]:
        for n, limit in policy.portion_limits[kind].items():
            amount = (product.nutrients.get(n) or 0.0) * serving / 100
            if amount > limit and n not in highs:
                highs.append(n)
                reasons.append(f"{n} high per portion of {serving:g} {unit}")
    return highs, reasons


def verdict_of(kind: Kind, highs: list[str], policy: Policy) -> Verdict:
    """The decision table of the policy (Lecture 10)."""
    if kind is Kind.DRINK and policy.refuse_sugary_drinks and "sugars" in highs:
        return Verdict.REFUSE
    if len(highs) >= policy.refuse_at:
        return Verdict.REFUSE
    if len(highs) >= policy.limit_at:
        return Verdict.LIMIT
    return Verdict.ALLOW


def decide(
    product: Product, policy: Policy = POLICY_V1, guess: Guess | None = None
) -> Decision:
    """The verdict of the policy on one product, with the reasons for it."""
    tag = f"{policy.name} v{policy.version}"
    missing = product.nutrients.missing()
    if missing:
        why = f"label does not give {', '.join(missing)}"
        return Decision(Verdict.REFUSE, (why,), product.kind, policy=tag)
    kind, guessed = product.kind, False
    if kind is None:
        if guess is None:
            return Decision(Verdict.REVIEW, ("kind not given",), None, policy=tag)
        kind, p = guess(product.name)
        if p < policy.min_confidence:
            why = f"kind not given; guess {kind.value} only {p:.2f} sure"
            return Decision(Verdict.REVIEW, (why,), None, policy=tag)
        guessed = True
    highs, reasons = high_nutrients(product, kind, policy)
    verdict = verdict_of(kind, highs, policy)
    if kind is Kind.DRINK and policy.refuse_sugary_drinks and "sugars" in highs:
        reasons.insert(0, "sugary drink")
    salt = levels(product, kind, policy)["salt"]
    warnings = () if salt is Level.LOW else (f"salt {salt.name.lower()}",)
    return Decision(verdict, tuple(reasons), kind, guessed, tag, warnings)
