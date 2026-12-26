"""Reading products.csv, the data of the course case (a selection of Open Food Facts,
India; ODbL)."""

from __future__ import annotations

import csv
import os
from pathlib import Path

from snackcheck.model import Product, parse_product

DEFAULT = Path(__file__).resolve().parents[2] / "data" / "products.csv"


def data_path() -> Path:
    return Path(os.environ.get("SNACKCHECK_DATA", DEFAULT))


def read_rows(path: Path | None = None) -> list[dict[str, str]]:
    with open(path or data_path(), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_products(path: Path | None = None) -> list[Product]:
    """Every product of the file; ValueError naming the line if a row is wrong."""
    out = []
    for i, row in enumerate(read_rows(path), start=2):
        try:
            out.append(parse_product(row))
        except ValueError as e:
            raise ValueError(f"line {i}: {e}") from e
    return out
