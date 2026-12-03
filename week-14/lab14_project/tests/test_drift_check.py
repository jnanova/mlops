"""Tests of the drift check (Lab 14). They need neither the data nor the model."""
import json

import numpy as np
import pandas as pd

from drift_check import psi, read_log


def test_psi_of_the_same_values_is_zero():
    ages = np.random.default_rng(1).integers(21, 80, size=1000)
    assert psi(ages, ages) == 0


def test_psi_finds_customers_ten_years_older():
    ages = np.random.default_rng(1).integers(21, 80, size=1000)
    assert psi(ages, ages + 10) > 0.25


def test_read_log_keeps_only_the_chosen_time_span(tmp_path):
    log_file = tmp_path / "predictions.jsonl"
    times = ["2026-11-08T10:00:00+00:00", "2026-11-08T10:05:00+00:00", "2026-11-08T10:10:00+00:00"]
    with open(log_file, "w") as f:
        for t in times:
            f.write(json.dumps({"time": t, "inputs": {"AGE": 30}, "probability_of_default": 0.1}) + "\n")
    log = read_log(log_file, start="2026-11-08T10:05:00", end="2026-11-08T10:10:00")
    assert list(log["time"]) == ["2026-11-08T10:05:00+00:00"]
    assert isinstance(log, pd.DataFrame)
