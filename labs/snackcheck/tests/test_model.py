import pytest

from snackcheck.model import Kind, parse_product

ROW = {
    "code": "8901063010031",
    "name": "Marie biscuits",
    "brand": "Britannia",
    "kind": "food",
    "energy_kcal": "441",
    "fat": "11",
    "saturated_fat": "5.4",
    "sugars": "22",
    "salt": "0.58",
    "serving": "30",
}


def test_a_good_row_is_parsed():
    p = parse_product(ROW)
    assert p.kind is Kind.FOOD
    assert p.nutrients.sugars == 22.0
    assert p.serving == 30.0


def test_an_empty_value_is_missing_not_zero():
    p = parse_product({**ROW, "salt": ""})
    assert p.nutrients.salt is None
    assert p.nutrients.missing() == ["salt"]


def test_an_empty_kind_is_unknown():
    assert parse_product({**ROW, "kind": ""}).kind is None


@pytest.mark.parametrize(
    "change, message",
    [
        ({"code": "89-0106"}, "not a barcode"),
        ({"name": "  "}, "no name"),
        ({"sugars": "lots"}, "could not convert"),
        ({"salt": "120"}, "not between 0 and 100"),
        ({"fat": "-1"}, "not between 0 and 100"),
        ({"kind": "liquid"}, "not a valid Kind"),
    ],
)
def test_a_bad_row_is_refused_with_a_clear_message(change, message):
    with pytest.raises(ValueError, match=message):
        parse_product({**ROW, **change})
