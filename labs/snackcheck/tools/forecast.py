"""When will the first release be ready? A forecast by simulation from the weeks so far
(Lecture 4).

    python3 tools/forecast.py

Each simulated future draws, week by week, one of the past weekly throughputs (stories
finished) at random, until the remaining stories are done. Many futures give a
distribution of the number of weeks; we report its percentiles. The seed fixes the
random numbers, so the output is the same every time.
"""

from __future__ import annotations

import random

PAST = [3, 5, 2, 4, 6, 3, 0, 4, 5, 3]  # stories finished in each of the last 10 weeks
REMAINING = 30  # stories left before the first release
RUNS = 10_000


def weeks_needed(rng: random.Random, past: list[int], remaining: int) -> int:
    weeks = 0
    while remaining > 0:
        remaining -= rng.choice(past)
        weeks += 1
    return weeks


def forecast(past: list[int], remaining: int, runs: int, seed: int = 506) -> list[int]:
    rng = random.Random(seed)
    return sorted(weeks_needed(rng, past, remaining) for _ in range(runs))


if __name__ == "__main__":
    ws = forecast(PAST, REMAINING, RUNS)
    mean = sum(PAST) / len(PAST)
    print(f"mean throughput {mean:.1f} stories a week")
    print(f"naive estimate {REMAINING / mean:.1f} weeks")
    for q in (50, 85, 95):
        print(f"{q}% of futures finish within {ws[int(q / 100 * RUNS) - 1]} weeks")
