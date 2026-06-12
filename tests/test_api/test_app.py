from __future__ import annotations

from pathlib import Path

import pytest
from starlette.testclient import TestClient

from data.raw.sample.generate_samples import generate_synthetic_features, save_synthetic_parquet
from src.api.app import app
from src.models.trainer import FEATURE_COLS, run_training


@pytest.fixture
def client(tmp_path: Path, monkeypatch):
    df = generate_synthetic_features(n_batches=20, seed=42)
    parquet = tmp_path / "features.parquet"
    save_synthetic_parquet(df, parquet)
    run_training(parquet, tmp_path)
    model_path = tmp_path / "linear_regression.joblib"
    monkeypatch.setenv("MODEL_PATH", str(model_path))
    with TestClient(app) as c:
        yield c


@pytest.fixture
def sample_payload() -> dict:
    return {"batch_id": "BATCH-TEST-001", **dict.fromkeys(FEATURE_COLS, 1.0)}


@pytest.mark.integration
def test_predict_returns_200_with_valid_features(client, sample_payload):
    resp = client.post("/predict", json=sample_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "predicted_f_value" in data
    assert "pass_fail" in data
    assert data["confidence"] in ("HIGH", "LOW")
    assert data["batch_id"] == "BATCH-TEST-001"


@pytest.mark.unit
def test_predict_returns_422_with_missing_feature(client):
    resp = client.post("/predict", json={"batch_id": "B-001", "max_temperature": 122.0})
    assert resp.status_code == 422


@pytest.mark.unit
def test_health_returns_model_loaded_true(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["model_loaded"] is True
    assert data["status"] == "ok"


@pytest.mark.integration
def test_predict_batch_returns_list_response(client, sample_payload):
    items = [sample_payload, {**sample_payload, "batch_id": "BATCH-TEST-002"}]
    resp = client.post("/predict/batch", json={"items": items})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["results"]) == 2
    assert data["total"] == 2
    assert data["n_pass"] + data["n_fail"] == 2
