"""Shared fixtures of the tests of snackcheck."""

from __future__ import annotations

import pytest

from snackcheck.data import load_products
from snackcheck.model import Kind, Nutrients, Product


@pytest.fixture(scope="session")
def products() -> list[Product]:
    """All the products of data/products.csv, read once for the whole test run."""
    return load_products()


@pytest.fixture
def make_product():
    """A factory: make_product(sugars=30) is a food with every other nutrient low."""

    def make(
        kind: Kind | None = Kind.FOOD,
        fat=1.0,
        saturated_fat=0.5,
        sugars=2.0,
        salt=0.1,
        serving=None,
        name="Test snack",
        code="0000000000017",
    ) -> Product:
        return Product(
            code=code,
            name=name,
            brand="Test",
            kind=kind,
            nutrients=Nutrients(
                fat=fat, saturated_fat=saturated_fat, sugars=sugars, salt=salt
            ),
            serving=serving,
        )

    return make
