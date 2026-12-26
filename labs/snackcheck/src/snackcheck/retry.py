"""Calling something that may fail for a moment (a network service, a shared file):
retries with exponential backoff and full jitter, a limited number of times.

Without jitter, many clients that failed together retry together, and the service that
is trying to recover is hit by a new wave of requests every time (a "retry storm"); with
it, their retries spread out.
"""

from __future__ import annotations

import random
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def delays(
    attempts: int,
    base: float = 0.1,
    cap: float = 5.0,
    rng: Callable[[], float] = random.random,
) -> list[float]:
    """The waits before retries 1 .. attempts-1: the k-th is uniform in [0, min(cap,
    base * 2**k)]."""
    return [rng() * min(cap, base * 2**k) for k in range(attempts - 1)]


def call_with_retry(
    fn: Callable[[], T],
    attempts: int = 5,
    base: float = 0.1,
    cap: float = 5.0,
    retry_on: tuple[type[BaseException], ...] = (TimeoutError, ConnectionError),
    sleep: Callable[[float], None] = time.sleep,
    rng: Callable[[], float] = random.random,
) -> T:
    """fn(), tried up to `attempts` times; errors not in retry_on are raised at once;
    the last error is raised."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    waits = delays(attempts, base, cap, rng)
    for k in range(attempts):
        try:
            return fn()
        except retry_on:
            if k == attempts - 1:
                raise
            sleep(waits[k])
    raise AssertionError("unreachable")
