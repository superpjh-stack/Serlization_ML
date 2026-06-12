from __future__ import annotations

import pytest
from starlette.testclient import TestClient

from src.api.app import app
from src.models.trainer import FEATURE_COLS, run_training
from src.pipelines.pipeline import run_pipeline


@pytest.mark.e2e
def test_e2e_fullstack_raw_to_api_batch_predict(sample_raw_dir, tmp_path, monkeypatch):
    """FR-05: raw CSV → run_pipeline → run_training → API /predict/batch (3 items) → 3 results."""
    # Step 1: Data pipeline
    parquet_path = tmp_path / "features.parquet"
    df = run_pipeline(sample_raw_dir, parquet_path)
    assert parquet_path.exists(), "Pipeline did not produce features.parquet"
    assert len(df) > 0, "Pipeline returned empty DataFrame"

    # Step 2: Model training
    model_dir = tmp_path / "models"
    model_dir.mkdir()
    run_training(parquet_path, model_dir, model_names=["linear_regression"])
    model_path = model_dir / "linear_regression.joblib"
    assert model_path.exists(), "Training did not save linear_regression.joblib"

    # Step 3: API batch prediction — monkeypatch BEFORE TestClient context
    monkeypatch.setenv("MODEL_PATH", str(model_path))
    items = [
        {"batch_id": f"FS-{i:03d}", **{col: float(i + 1) for col in FEATURE_COLS}} for i in range(3)
    ]
    with TestClient(app) as client:
        resp = client.post("/predict/batch", json={"items": items})

    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert data["total"] == 3, f"Expected total=3, got {data['total']}"
    assert len(data["results"]) == 3, f"Expected 3 results, got {len(data['results'])}"
    total_pf = data["n_pass"] + data["n_fail"]
    assert total_pf == 3, f"n_pass={data['n_pass']} + n_fail={data['n_fail']} != 3"
