"""A weak test of level(): typical values only, far from every boundary (Lecture 33).
Every line passes, and yet mutants survive; run
    python3 tools/mutate.py src/snackcheck/thresholds.py \
        exercises/test_typical_values.py
"""

from snackcheck.thresholds import Level, level


def test_typical_values():
    assert level(1.0, 5.0, 22.5) is Level.LOW
    assert level(12.0, 5.0, 22.5) is Level.MEDIUM
    assert level(40.0, 5.0, 22.5) is Level.HIGH
