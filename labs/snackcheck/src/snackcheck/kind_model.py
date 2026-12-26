"""The machine learning component: a guess, from its name alone, of whether a product is
a drink.

Suppliers often leave out whether a product is a drink, and the thresholds of the policy
depend on it. KindModel learns the guess from the products whose kind is known: the name
is cut into overlapping pieces of 2 to 4 characters (so 'lassi', 'Lassi' and 'LASSI
200ml' share most pieces), and a logistic regression weighs them. The model is an
ordinary Python object with a small interface (guess), so the policy does not depend on
scikit-learn, and a test can replace the model with a stub.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline

from snackcheck.model import Kind, Product


def labelled(products: Sequence[Product]) -> list[Product]:
    return [p for p in products if p.kind is not None]


def split(
    products: Sequence[Product], test_share: float = 0.25, seed: int = 506
) -> tuple[list[Product], list[Product]]:
    """A random split of the labelled products into training and test products (the same
    split every time)."""
    items = sorted(labelled(products), key=lambda p: p.code)
    random.Random(seed).shuffle(items)
    k = round(len(items) * (1 - test_share))
    return items[:k], items[k:]


@dataclass
class KindModel:
    pipeline: Pipeline

    @classmethod
    def train(cls, products: Sequence[Product]) -> KindModel:
        names = [p.name for p in products]
        y = [1 if p.kind is Kind.DRINK else 0 for p in products]
        pipe = make_pipeline(
            TfidfVectorizer(
                analyzer="char_wb", ngram_range=(2, 4), min_df=2, sublinear_tf=True
            ),
            LogisticRegression(C=4.0, max_iter=2000),
        )
        pipe.fit(names, y)
        return cls(pipe)

    def p_drink(self, name: str) -> float:
        """The probability, as the model estimates it, that the product is a drink."""
        return float(self.pipeline.predict_proba([name])[0, 1])

    def guess(self, name: str) -> tuple[Kind, float]:
        """The more likely kind and its probability: the interface the policy uses
        (policy.Guess)."""
        p = self.p_drink(name)
        return (Kind.DRINK, p) if p >= 0.5 else (Kind.FOOD, 1 - p)
