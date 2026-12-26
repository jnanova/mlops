"""Where products are kept: the Repository pattern.

Every catalogue offers the same small interface (the Catalogue protocol), so the rest of
the program does not know whether the products come from a CSV file, a database or a
list made in a test.
"""

from __future__ import annotations

import csv
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Protocol

from snackcheck.model import Product, parse_product


class Catalogue(Protocol):
    def get(self, code: str) -> Product | None: ...
    def add(self, product: Product) -> None: ...
    def __iter__(self) -> Iterator[Product]: ...
    def __len__(self) -> int: ...


class InMemoryCatalogue:
    """A catalogue in a dictionary: for tests and small programs."""

    def __init__(self, products: Iterable[Product] = ()) -> None:
        self._items: dict[str, Product] = {}
        for p in products:
            self.add(p)

    def get(self, code: str) -> Product | None:
        return self._items.get(code)

    def add(self, product: Product) -> None:
        if product.code in self._items:
            raise ValueError(f"product {product.code} is already in the catalogue")
        self._items[product.code] = product

    def __iter__(self) -> Iterator[Product]:
        return iter(self._items.values())

    def __len__(self) -> int:
        return len(self._items)


class CsvCatalogue(InMemoryCatalogue):
    """A catalogue read from a CSV file with the columns of products.csv. Rows that
    cannot be parsed are not loaded; they are kept in .rejected as (line, message), so
    that a person can correct them."""

    def __init__(self, path: Path) -> None:
        super().__init__()
        self.path = Path(path)
        self.rejected: list[tuple[int, str]] = []
        with open(self.path, newline="", encoding="utf-8") as f:
            for line, row in enumerate(csv.DictReader(f), start=2):
                try:
                    self.add(parse_product(row))
                except ValueError as e:
                    self.rejected.append((line, str(e)))
