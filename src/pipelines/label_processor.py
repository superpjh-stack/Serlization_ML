from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.logging_config import get_logger
from src.pipelines.feature_engineering import SensorFeatures
from src.schemas.ml_feature import MLFeature
from src.schemas.quality import QualityResult

logger = get_logger(__name__)


def load_quality_csv(path: Path) -> dict[str, QualityResult]:
    """quality_results.csv 로드. batch_id → QualityResult 매핑 반환."""
    df = pd.read_csv(path)
    results: dict[str, QualityResult] = {}
    for _, row in df.iterrows():
        qr = QualityResult(
            result_id=str(row["result_id"]),
            batch_id=str(row["batch_id"]),
            f_value=float(row["f_value"]),
            f_value_pass=str(row["f_value_pass"]).lower() == "true",
            appearance_score=int(row["appearance_score"]),
            texture_score=int(row["texture_score"]),
            color_score=int(row["color_score"]),
            overall_pass=str(row["overall_pass"]).lower() == "true",
            inspected_at=pd.to_datetime(row["inspected_at"]).to_pydatetime(),
            inspector_id=str(row["inspector_id"]),
        )
        results[qr.batch_id] = qr
    return results


def build_ml_feature(features: SensorFeatures, quality: QualityResult) -> MLFeature:
    """SensorFeatures + QualityResult → MLFeature 결합."""
    return MLFeature(
        batch_id=features["batch_id"],
        max_temperature=features["max_temperature"],
        min_temperature=features["min_temperature"],
        mean_hold_temperature=features["mean_hold_temperature"],
        std_hold_temperature=features["std_hold_temperature"],
        mean_hold_pressure=features["mean_hold_pressure"],
        pressure_stability=features["pressure_stability"],
        actual_hold_duration=features["actual_hold_duration"],
        come_up_duration=features["come_up_duration"],
        cooling_duration=features["cooling_duration"],
        temp_overshoot=features["temp_overshoot"],
        calculated_f_value=quality.f_value,
    )


def process_labels(
    features_map: dict[str, SensorFeatures],
    quality_map: dict[str, QualityResult],
) -> list[MLFeature]:
    """SensorFeatures dict + QualityResult dict → MLFeature 리스트 결합."""
    ml_features: list[MLFeature] = []
    for batch_id, features in features_map.items():
        if batch_id not in quality_map:
            logger.warning("quality_result_missing", batch_id=batch_id)
            continue
        ml_features.append(build_ml_feature(features, quality_map[batch_id]))
    logger.info("labels_processed", count=len(ml_features))
    return ml_features
