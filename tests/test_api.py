import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MODEL_DIR", str(ROOT / "enhanced_toxic_comment_model"))

import core_api_refactored as api  # noqa: E402

INSULT = "You are an idiot and nobody wants you here."
FRIENDLY = "This is a perfectly friendly sentence about the weather. "


@pytest.fixture(scope="module")
def client():
    with TestClient(api.app) as test_client:
        yield test_client


def predict(client, text):
    response = client.post("/predict", json={"text": text})
    assert response.status_code == 200
    return response.json()


def test_health_reports_loaded_model(client):
    assert client.get("/health").json()["model_loaded"] is True


def test_health_reports_missing_model(client, monkeypatch):
    monkeypatch.setattr(api.predictor, "model", None)
    assert client.get("/health").json()["model_loaded"] is False


def test_comment_below_thresholds_is_non_toxic(client):
    result = predict(client, "Your code is garbage.")
    assert result["classification"] == "non_toxic"
    assert result["overall_score"] == max(result["category_scores"].values())


def test_insult_is_flagged(client):
    assert predict(client, INSULT)["classification"] != "non_toxic"


def test_insult_at_end_of_long_comment_is_flagged(client):
    # About 450 tokens, so the insult is outside the first window of 256
    assert predict(client, FRIENDLY * 40 + INSULT)["classification"] != "non_toxic"


def test_long_friendly_comment_is_non_toxic(client):
    assert predict(client, FRIENDLY * 40)["classification"] == "non_toxic"


@pytest.mark.parametrize("text, status", [("   ", 400), ("a" * 10_001, 422)])
def test_bad_input_is_rejected(client, text, status):
    assert client.post("/predict", json={"text": text}).status_code == status
