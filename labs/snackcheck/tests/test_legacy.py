"""Characterisation test of the legacy script (Lecture 26): it records what the script
does today, right or wrong, so that a refactoring that changes its output by accident is
caught."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_legacy_output_unchanged():
    out = subprocess.run(
        [sys.executable, "legacy/canteen_check.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert out == (ROOT / "legacy" / "expected_output.txt").read_text(encoding="utf-8")
