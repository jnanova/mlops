"""Tests for the web service, with Flask's test client: no server is started."""
import json

import pytest

import app as service

with open("examples/customer.json") as f:
    EXAMPLE = json.load(f)


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A test client for the service. Both logs are written to a temporary folder."""
    monkeypatch.setattr(service, "LOG_FILE", tmp_path / "predictions.jsonl")
    monkeypatch.setattr(service, "REFUSED_LOG_FILE", tmp_path / "refused.jsonl")
    service.app.config["TESTING"] = True
    return service.app.test_client()


def test_health_says_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_predict_gives_the_known_answer_for_the_example(client):
    response = client.post("/predict", json=EXAMPLE)
    assert response.status_code == 200
    answer = response.get_json()
    assert answer["probability_of_default"] == 0.6667
    assert answer["predicted_default"] is True


def test_predict_refuses_text_with_status_400(client):
    response = client.post("/predict", json=dict(EXAMPLE, AGE="thirty-five"))
    assert response.status_code == 400
    assert response.get_json()["problems"] == {"AGE": "must be a whole number"}


def test_predict_refuses_a_list_of_customers(client):
    response = client.post("/predict", json=[EXAMPLE, EXAMPLE])
    assert response.status_code == 400
    assert response.get_json()["error"] == "Send one customer as a JSON object."


def test_each_prediction_is_written_to_the_log(client, tmp_path):
    client.post("/predict", json=EXAMPLE)
    client.post("/predict", json=dict(EXAMPLE, PAY_0=-1))
    lines = (tmp_path / "predictions.jsonl").read_text().splitlines()
    assert len(lines) == 2
    record = json.loads(lines[1])
    assert record["source"] == "api"
    assert record["probability_of_default"] == 0.2792


def test_a_refused_request_goes_only_to_the_log_of_refused_requests(client, tmp_path):
    client.post("/predict", json=dict(EXAMPLE, LIMIT_BAL=-50000))
    assert not (tmp_path / "predictions.jsonl").exists()
    record = json.loads((tmp_path / "refused.jsonl").read_text())
    assert record["problems"] == {"LIMIT_BAL": "must be from 10000 to 1000000"}
    assert "inputs" not in record


def test_form_page_opens(client):
    response = client.get("/form")
    assert response.status_code == 200
    assert "<h1>Credit default check</h1>" in response.get_data(as_text=True)


def test_form_shows_the_problem_with_status_400(client):
    form_data = {name: str(value) for name, value in EXAMPLE.items()}
    form_data["AGE"] = "150"
    response = client.post("/form", data=form_data)
    assert response.status_code == 400
    assert "<li>AGE: must be from 21 to 75</li>" in response.get_data(as_text=True)


def test_health_and_the_log_name_the_commit(client, monkeypatch, tmp_path):
    monkeypatch.setattr(service, "COMMIT", "abc1234")
    assert client.get("/health").get_json()["commit"] == "abc1234"
    client.post("/predict", json=EXAMPLE)
    record = json.loads((tmp_path / "predictions.jsonl").read_text())
    assert record["commit"] == "abc1234"
