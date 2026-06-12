from __future__ import annotations

from pathlib import Path

import pytest

from data.raw.sample.generate_samples import generate_synthetic_features, save_synthetic_parquet
from src.exceptions import ModelNotFoundError
from src.models.predictor import load_model, predict_f_value, predict_pass_fail
from src.models.trainer import FEATURE_COLS, load_features, save_model, train_model


@pytest.fixture
def trained_model_path(tmp_path: Path) -> Path:
    df = generate_synthetic_features(n_batches=20, seed=42)
    parquet = tmp_path / "features.parquet"
    save_synthetic_parquet(df, parquet)
    X, y = load_features(parquet)
    pipeline, _ = train_model(X, y, "linear_regression")
    model_path = tmp_path / "linear_regression.joblib"
    save_model(pipeline, model_path)
    return model_path


@pytest.fixture
def sample_features() -> dict[str, float]:
    return dict.fromkeys(FEATURE_COLS, 1.0)


@pytest.mark.integration
def test_predict_f_value_returns_float(
    trained_model_path: Path,
    sample_features: dict[str, float],
) -> None:
    pipeline = load_model(trained_model_path)
    result = predict_f_value(pipeline, sample_features)
    assert isinstance(result, float)


@pytest.mark.integration
def test_predict_pass_fail_high_temp_features(trained_model_path: Path) -> None:
    pipeline = load_model(trained_model_path)
    high_f_features = {
        "max_temperature": 122.0,
        "min_temperature": 25.0,
        "mean_hold_temperature": 121.5,
        "std_hold_temperature": 0.2,
        "mean_hold_pressure": 202.0,
        "pressure_stability": 0.3,
        "actual_hold_duration": 35.0,
        "come_up_duration": 20.0,
        "cooling_duration": 15.0,
        "temp_overshoot": 0.4,
    }
    result = predict_pass_fail(pipeline, high_f_features)
    assert isinstance(result, bool)


@pytest.mark.unit
def test_load_model_missing_file_raises_error(tmp_path: Path) -> None:
    with pytest.raises(ModelNotFoundError):
        load_model(tmp_path / "nonexistent.joblib")
