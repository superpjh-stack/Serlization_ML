from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.logging_config import get_logger
from src.models.evaluator import EvalMetrics, evaluate

logger = get_logger(__name__)

FEATURE_COLS: list[str] = [
    "max_temperature",
    "min_temperature",
    "mean_hold_temperature",
    "std_hold_temperature",
    "mean_hold_pressure",
    "pressure_stability",
    "actual_hold_duration",
    "come_up_duration",
    "cooling_duration",
    "temp_overshoot",
]
LABEL_COL: str = "calculated_f_value"
MODEL_NAMES: list[str] = ["linear_regression", "xgboost"]


def load_features(parquet_path: Path) -> tuple[pd.DataFrame, pd.Series]:
    """Parquet → (X, y). LABEL_COL을 y로, FEATURE_COLS를 X로 분리."""
    df = pd.read_parquet(parquet_path)
    return df[FEATURE_COLS], df[LABEL_COL]


def build_pipeline(model_name: str) -> Pipeline:
    """모델 이름 → sklearn Pipeline 생성."""
    if model_name == "linear_regression":
        estimator = LinearRegression()
    elif model_name == "xgboost":
        from xgboost import XGBRegressor

        estimator = XGBRegressor(n_estimators=100, random_state=42, verbosity=0)
    else:
        raise ValueError(f"Unknown model_name: {model_name!r}. Choose from {MODEL_NAMES}")
    return Pipeline([("scaler", StandardScaler()), ("model", estimator)])


def train_model(
    X: pd.DataFrame,
    y: pd.Series,
    model_name: str,
) -> tuple[Pipeline, EvalMetrics]:
    """Pipeline 훈련 + 평가."""
    pipeline = build_pipeline(model_name)
    if len(X) >= 10:
        from sklearn.model_selection import train_test_split

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        pipeline.fit(X_train, y_train)
        metrics = evaluate(pipeline, X_test, y_test, model_name)
    else:
        pipeline.fit(X, y)
        metrics = evaluate(pipeline, X, y, model_name)
    logger.info(
        "training_complete",
        model_name=model_name,
        rmse=round(metrics["rmse"], 4),
        r2=round(metrics["r2"], 4),
    )
    return pipeline, metrics


def save_model(pipeline: Pipeline, output_path: Path) -> None:
    """fitted Pipeline을 joblib으로 저장."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, output_path)
    logger.info("model_saved", path=str(output_path))


def run_training(
    parquet_path: Path,
    output_dir: Path,
    model_names: list[str] | None = None,
) -> dict[str, EvalMetrics]:
    """전체 훈련 파이프라인."""
    names = model_names or MODEL_NAMES
    logger.info("training_started", parquet=str(parquet_path), models=names)
    X, y = load_features(parquet_path)
    results: dict[str, EvalMetrics] = {}
    for name in names:
        pipeline, metrics = train_model(X, y, name)
        save_model(pipeline, output_dir / f"{name}.joblib")
        results[name] = metrics
    logger.info("training_pipeline_complete", model_count=len(results))
    return results
