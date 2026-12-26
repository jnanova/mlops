"""Retries tested without waiting: the clock and the random numbers are given to the
function (test doubles)."""

import pytest

from snackcheck.retry import call_with_retry, delays


def test_delays_grow_and_are_capped():
    assert delays(6, base=0.1, cap=1.0, rng=lambda: 1.0) == [0.1, 0.2, 0.4, 0.8, 1.0]


def test_it_retries_then_succeeds():
    answers = iter([TimeoutError(), ConnectionError(), "ok"])
    waited = []

    def flaky():
        a = next(answers)
        if isinstance(a, Exception):
            raise a
        return a

    assert (
        call_with_retry(flaky, attempts=5, sleep=waited.append, rng=lambda: 0.5) == "ok"
    )
    assert waited == [0.05, 0.1]


def test_other_errors_are_not_retried():
    calls = []

    def broken():
        calls.append(1)
        raise KeyError("no such product")

    with pytest.raises(KeyError):
        call_with_retry(broken, sleep=lambda s: None)
    assert len(calls) == 1


def test_the_last_error_is_raised():
    def down():
        raise ConnectionError("service down")

    with pytest.raises(ConnectionError):
        call_with_retry(down, attempts=3, sleep=lambda s: None)
