from __future__ import annotations

import pytest

from src.models.trainer import FEATURE_COLS

_SAMPLE_PAYLOAD = {
    "batch_id": "E2E-API-001",
    **dict.fromkeys(FEATURE_COLS, 1.0),
}


@pytest.mark.e2e
def test_e2e_api_predict_single_batch(api_client):
    """FR-04: trained model served by FastAPI → POST /predict → valid PredictResponse."""
    resp = api_client.post("/predict", json=_SAMPLE_PAYLOAD)

    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"

    data = resp.json()
    assert "predicted_f_value" in data, f"Response missing 'predicted_f_value': {data}"
    pf_val = data["predicted_f_value"]
    assert isinstance(pf_val, float), f"Expected float, got {type(pf_val)}: {pf_val}"
    assert "pass_fail" in data, f"Response missing 'pass_fail': {data}"
    pf = data["pass_fail"]
    assert isinstance(pf, bool), f"Expected bool, got {type(pf)}: {pf}"
    assert data["confidence"] in ("HIGH", "LOW"), f"Unexpected confidence: {data['confidence']}"
    assert data["batch_id"] == "E2E-API-001"
