"""Latency test, with the thresholds of the textbook (Chapter 5, page 65)."""
import json
import time

import numpy as np

import app as service

with open("examples/customer.json") as f:
    EXAMPLE = json.load(f)


def test_predict_is_fast_enough(tmp_path, monkeypatch):
    monkeypatch.setattr(service, "LOG_FILE", tmp_path / "predictions.jsonl")
    service.app.config["TESTING"] = True
    client = service.app.test_client()
    times_ms = []
    for _ in range(200):
        start = time.perf_counter()
        response = client.post("/predict", json=EXAMPLE)
        times_ms.append((time.perf_counter() - start) * 1000)
        assert response.status_code == 200
    times_ms = np.array(times_ms)
    print(f"\n200 requests: mean {times_ms.mean():.1f} ms, "
          f"95th percentile {np.percentile(times_ms, 95):.1f} ms, "
          f"slowest {times_ms.max():.1f} ms")
    assert times_ms.mean() <= 100                 # average at most 100 ms
    assert (times_ms > 200).mean() <= 0.05        # at most 5% of requests over 200 ms
