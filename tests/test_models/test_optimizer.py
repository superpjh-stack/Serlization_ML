from __future__ import annotations

from pathlib import Path

import pytest
from sklearn.dummy import DummyRegressor
from sklearn.pipeline import Pipeline

from data.raw.sample.generate_samples import generate_synthetic_features, save_synthetic_parquet
from src.models.optimizer import (
    CVResult,
    cross_validate,
    select_best_model,
    tune_hyperparameters,
)
from src.models.trainer import build_pipeline, load_features


@pytest.fixture
def feature_data(tmp_path: Path):
    df = generate_synthetic_features(n_batches=20, seed=42)
    parquet = tmp_path / "features.parquet"
    save_synthetic_parquet(df, parquet)
    return load_features(parquet)


@pytest.mark.unit
def test_cross_validate_returns_valid_cv_result(feature_data):
    X, y = feature_data
    pipeline = build_pipeline("linear_regression")
    result = cross_validate(pipeline, X, y, model_name="linear_regression")

    assert result["model_name"] == "linear_regression"
    assert isinstance(result["cv_rmse_mean"], float)
    assert isinstance(result["cv_rmse_std"], float)
    assert result["cv_rmse_std"] >= 0.0
    assert isinstance(result["cv_r2_mean"], float)


@pytest.mark.integration
def test_tune_hyperparameters_returns_fitted_pipeline(feature_data):
    X, y = feature_data
    tuned_pipe, best_params = tune_hyperparameters(X, y)

    assert isinstance(tuned_pipe, Pipeline)
    assert isinstance(best_params, dict)
    assert "model__n_estimators" in best_params


@pytest.mark.unit
def test_select_best_model_picks_lowest_rmse():
    cv_results: list[CVResult] = [
        CVResult(model_name="a", cv_rmse_mean=2.0, cv_rmse_std=0.1, cv_r2_mean=0.8),
        CVResult(model_name="b", cv_rmse_mean=0.5, cv_rmse_std=0.05, cv_r2_mean=0.95),
    ]
    pipelines = {
        "a": Pipeline([("model", DummyRegressor())]),
        "b": Pipeline([("model", DummyRegressor())]),
    }
    best_name, best_pipe = select_best_model(cv_results, pipelines)

    assert best_name == "b"
    assert best_pipe is pipelines["b"]
