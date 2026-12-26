"""A summary of the decisions for a whole catalogue."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from snackcheck.policy import Decision, Verdict


def summary(decisions: Iterable[Decision]) -> Counter[Verdict]:
    return Counter(d.verdict for d in decisions)


def format_summary(counts: Counter[Verdict]) -> str:
    total = sum(counts.values())
    lines = [
        f"{v.value:<7}{counts[v]:>6}{100 * counts[v] / total:>7.1f}%" for v in Verdict
    ]
    return "\n".join(lines + [f"{'total':<7}{total:>6}"])
