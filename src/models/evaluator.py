from __future__ import annotations

from typing import TypedDict

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline

from src.validators.rules import F_VALUE_THRESHOLD


class EvalMetrics(TypedDict):
    model_name: str
    rmse: float
    mae: float
    r2: float
    f0_classification_accuracy: float


def evaluate(
    pipeline: Pipeline,
    X: pd.DataFrame,
    y: pd.Series,
    model_name: str,
) -> EvalMetrics:
    """예측 후 RMSE/MAE/R²/F₀ 분류 정확도 계산."""
    y_pred = pipeline.predict(X)
    pred_pass = y_pred >= F_VALUE_THRESHOLD
    true_pass = y.values >= F_VALUE_THRESHOLD
    return EvalMetrics(
        model_name=model_name,
        rmse=float(np.sqrt(mean_squared_error(y, y_pred))),
        mae=float(mean_absolute_error(y, y_pred)),
        r2=float(r2_score(y, y_pred)),
        f0_classification_accuracy=float((pred_pass == true_pass).mean()),
    )


def compare_models(metrics_list: list[EvalMetrics]) -> EvalMetrics:
    """RMSE 기준 최적 모델 반환."""
    return min(metrics_list, key=lambda m: m["rmse"])
