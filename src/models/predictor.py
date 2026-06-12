from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.pipeline import Pipeline

from src.exceptions import ModelNotFoundError
from src.models.trainer import FEATURE_COLS
from src.validators.rules import F_VALUE_THRESHOLD


def load_model(model_path: Path) -> Pipeline:
    """joblib 파일 로드. 파일 없으면 ModelNotFoundError."""
    if not model_path.exists():
        raise ModelNotFoundError(model_path=str(model_path))
    return joblib.load(model_path)


def predict_f_value(
    pipeline: Pipeline,
    features: dict[str, float],
) -> float:
    """단일 배치 피처 dict → F₀값 예측."""
    missing = set(FEATURE_COLS) - set(features)
    if missing:
        raise ValueError(f"Missing feature keys: {missing}")
    X = pd.DataFrame([{col: features[col] for col in FEATURE_COLS}])
    return float(pipeline.predict(X)[0])


def predict_pass_fail(
    pipeline: Pipeline,
    features: dict[str, float],
    threshold: float = F_VALUE_THRESHOLD,
) -> bool:
    """F₀값 예측 후 threshold 이상이면 True(합격)."""
    return predict_f_value(pipeline, features) >= threshold
