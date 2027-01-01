"""The tests. Run:  python3 -m pytest"""
import pytest

import work


def test_example():
    assert work.example([1, 2, 6]) == pytest.approx(3)
