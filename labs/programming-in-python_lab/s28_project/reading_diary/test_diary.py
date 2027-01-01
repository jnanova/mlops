"""The tests of the reading diary. Run:  python3 -m pytest"""
import pytest

from diary import Evening, evenings_needed, pages_by_month, pages_left, read_diary

DAYS = [Evening("2026-01-30", "A", 20), Evening("2026-01-31", "A", 30), Evening("2026-02-01", "B", 10)]


def test_pages_by_month():
    assert pages_by_month(DAYS) == {"2026-01": 50, "2026-02": 10}


def test_no_evenings():
    assert pages_by_month([]) == {}


def test_finished_books_are_left_out():
    assert pages_left(DAYS, {"A": 50, "B": 25}) == {"B": 15}


# pytest runs this test three times, once for each pair of values
@pytest.mark.parametrize("pages, want", [(20, 1), (21, 2), (40, 2)])
def test_evenings_are_rounded_up(pages, want):
    assert evenings_needed(pages, DAYS) == want


# tmp_path is an empty folder that pytest makes for the test; match asks that the message contains these words
def test_a_wrong_line_is_refused(tmp_path):
    path = tmp_path / "diary.csv"
    path.write_text("date,book,pages\n2026-01-01,A,-3\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        read_diary(path)
