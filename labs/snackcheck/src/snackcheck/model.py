"""The values of the domain: kinds of product, nutrients and products.

Products are parsed once, at the boundary, from the rows of a CSV file (parse_product);
after that, the rest of the package can rely on the types: a Product always has a code
and a name, its nutrients are floats or None, never strings or negative numbers.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

NUTRIENTS = ("fat", "saturated_fat", "sugars", "salt")


class Kind(Enum):
    FOOD = "food"
    DRINK = "drink"


@dataclass(frozen=True)
class Nutrients:
    """Grams per 100 g (food) or per 100 ml (drink); None where the label does not say.
    """

    fat: float | None
    saturated_fat: float | None
    sugars: float | None
    salt: float | None

    def get(self, name: str) -> float | None:
        if name not in NUTRIENTS:
            raise KeyError(name)
        value: float | None = getattr(self, name)
        return value

    def missing(self) -> list[str]:
        return [n for n in NUTRIENTS if self.get(n) is None]


@dataclass(frozen=True)
class Product:
    code: str
    name: str
    brand: str
    kind: Kind | None  # None: the supplier did not say whether it is a drink
    nutrients: Nutrients
    serving: float | None = None  # one portion, in g or ml; None if not given


def _number(row: dict[str, str], key: str) -> float | None:
    text = (row.get(key) or "").strip()
    if text == "":
        return None
    value = float(text)  # raises ValueError for text that is not a number
    if not 0.0 <= value <= 100.0 and key in NUTRIENTS:
        raise ValueError(f"{key} = {value} is not between 0 and 100 g per 100 g")
    if value < 0:
        raise ValueError(f"{key} = {value} is negative")
    return value


def parse_product(row: dict[str, str]) -> Product:
    """A Product from one row of products.csv; ValueError with a clear message if the
    row is wrong."""
    code = (row.get("code") or "").strip()
    name = (row.get("name") or "").strip()
    if not code.isdigit():
        raise ValueError(f"code {code!r} is not a barcode")
    if not name:
        raise ValueError(f"product {code} has no name")
    kind_text = (row.get("kind") or "").strip().lower()
    kind = (
        Kind(kind_text) if kind_text else None
    )  # raises ValueError for an unknown kind
    nutrients = Nutrients(**{n: _number(row, n) for n in NUTRIENTS})
    return Product(
        code=code,
        name=name,
        brand=(row.get("brand") or "").strip(),
        kind=kind,
        nutrients=nutrients,
        serving=_number(row, "serving"),
    )
