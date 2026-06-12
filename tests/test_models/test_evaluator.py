from __future__ import annotations

import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.models.evaluator import EvalMetrics, compare_models, evaluate


@pytest.fixture
def simple_pipeline() -> Pipeline:
    pipeline = Pipeline([("scaler", StandardScaler()), ("model", LinearRegression())])
    X = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0, 5.0]})
    y = pd.Series([2.0, 4.0, 6.0, 8.0, 10.0])
    pipeline.fit(X, y)
    return pipeline


@pytest.fixture
def X_y() -> tuple[pd.DataFrame, pd.Series]:
    X = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0, 5.0]})
    y = pd.Series([2.0, 4.0, 6.0, 8.0, 10.0])
    return X, y


@pytest.mark.unit
def test_evaluate_returns_all_metrics(
    simple_pipeline: Pipeline,
    X_y: tuple[pd.DataFrame, pd.Series],
) -> None:
    X, y = X_y
    metrics = evaluate(simple_pipeline, X, y, "linear_regression")
    assert set(metrics.keys()) == {"model_name", "rmse", "mae", "r2", "f0_classification_accuracy"}
    assert metrics["rmse"] >= 0.0
    assert metrics["mae"] >= 0.0
    assert metrics["model_name"] == "linear_regression"


@pytest.mark.unit
def test_f0_classification_accuracy_range(
    simple_pipeline: Pipeline,
    X_y: tuple[pd.DataFrame, pd.Series],
) -> None:
    X, y = X_y
    metrics = evaluate(simple_pipeline, X, y, "linear_regression")
    assert 0.0 <= metrics["f0_classification_accuracy"] <= 1.0


@pytest.mark.unit
def test_compare_models_returns_lowest_rmse() -> None:
    m1: EvalMetrics = {
        "model_name": "a",
        "rmse": 2.0,
        "mae": 1.5,
        "r2": 0.8,
        "f0_classification_accuracy": 0.9,
    }
    m2: EvalMetrics = {
        "model_name": "b",
        "rmse": 0.5,
        "mae": 0.4,
        "r2": 0.95,
        "f0_classification_accuracy": 0.95,
    }
    best = compare_models([m1, m2])
    assert best["model_name"] == "b"
