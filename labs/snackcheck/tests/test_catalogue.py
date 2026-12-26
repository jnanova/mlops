from snackcheck.catalogue import CsvCatalogue, InMemoryCatalogue

HEADER = (
    "code,name,brand,kind,group,energy_kcal,fat,saturated_fat,sugars,salt,serving\n"
)


def test_in_memory_catalogue(make_product):
    cat = InMemoryCatalogue([make_product(code="1"), make_product(code="2")])
    assert len(cat) == 2
    assert cat.get("2").code == "2"
    assert cat.get("3") is None


def test_csv_catalogue_keeps_the_rows_it_cannot_read(tmp_path):
    f = tmp_path / "products.csv"
    f.write_text(
        HEADER
        + "8901063010031,Marie biscuits,Britannia,food,,441,11,5.4,22,0.58,30\n"
        + "8901063010048,Mystery,Nobody,food,,100,1,0.5,lots,0.1,\n",
        encoding="utf-8",
    )
    cat = CsvCatalogue(f)
    assert [p.name for p in cat] == ["Marie biscuits"]
    assert cat.rejected == [(3, "could not convert string to float: 'lots'")]
