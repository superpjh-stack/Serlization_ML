from __future__ import annotations

from pathlib import Path

import pytest
from sklearn.pipeline import Pipeline

from data.raw.sample.generate_samples import generate_synthetic_features, save_synthetic_parquet
from src.models.trainer import (
    build_pipeline,
    load_features,
    save_model,
    train_model,
)


@pytest.fixture
def synthetic_parquet(tmp_path: Path) -> Path:
    df = generate_synthetic_features(n_batches=20, seed=42)
    path = tmp_path / "features.parquet"
    save_synthetic_parquet(df, path)
    return path


@pytest.mark.unit
def test_build_pipeline_linear_regression_returns_pipeline() -> None:
    pipeline = build_pipeline("linear_regression")
    assert isinstance(pipeline, Pipeline)
    assert "scaler" in pipeline.named_steps
    assert "model" in pipeline.named_steps


@pytest.mark.unit
def test_build_pipeline_unknown_model_raises_value_error() -> None:
    with pytest.raises(ValueError, match="Unknown model_name"):
        build_pipeline("nonexistent_model")


@pytest.mark.integration
def test_train_model_with_synthetic_data_returns_metrics(
    synthetic_parquet: Path,
) -> None:
    X, y = load_features(synthetic_parquet)
    pipeline, metrics = train_model(X, y, "linear_regression")
    assert isinstance(pipeline, Pipeline)
    assert "rmse" in metrics
    assert "r2" in metrics
    assert metrics["rmse"] >= 0.0


@pytest.mark.integration
def test_save_and_load_model_predictions_match(
    synthetic_parquet: Path,
    tmp_path: Path,
) -> None:
    import joblib

    X, y = load_features(synthetic_parquet)
    pipeline, _ = train_model(X, y, "linear_regression")
    model_path = tmp_path / "linear_regression.joblib"
    save_model(pipeline, model_path)

    loaded = joblib.load(model_path)
    pred_original = pipeline.predict(X)
    pred_loaded = loaded.predict(X)
    assert list(pred_original) == pytest.approx(list(pred_loaded), rel=1e-5)
