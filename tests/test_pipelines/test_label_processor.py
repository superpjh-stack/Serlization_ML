from __future__ import annotations

from pathlib import Path

import pytest

from src.pipelines.feature_engineering import SensorFeatures
from src.pipelines.label_processor import build_ml_feature, load_quality_csv, process_labels
from src.schemas.quality import QualityResult

SAMPLE_DIR = Path("data/raw/sample")


@pytest.fixture
def sample_quality_map() -> dict[str, QualityResult]:
    return load_quality_csv(SAMPLE_DIR / "quality_results.csv")


@pytest.fixture
def sample_features() -> SensorFeatures:
    return SensorFeatures(
        batch_id="BATCH-20260611-001",
        max_temperature=122.0,
        min_temperature=25.0,
        mean_hold_temperature=121.45,
        std_hold_temperature=0.28,
        mean_hold_pressure=202.5,
        pressure_stability=0.3,
        actual_hold_duration=18.0,
        come_up_duration=4.0,
        cooling_duration=12.0,
        temp_overshoot=0.45,
    )


@pytest.mark.unit
def test_load_quality_csv_returns_two_results(
    sample_quality_map: dict[str, QualityResult],
) -> None:
    assert len(sample_quality_map) == 2
    assert "BATCH-20260611-001" in sample_quality_map
    assert sample_quality_map["BATCH-20260611-001"].f_value == pytest.approx(8.5)


@pytest.mark.unit
def test_build_ml_feature_copies_f_value(
    sample_features: SensorFeatures,
    sample_quality_map: dict[str, QualityResult],
) -> None:
    qr = sample_quality_map["BATCH-20260611-001"]
    ml = build_ml_feature(sample_features, qr)
    assert ml.batch_id == "BATCH-20260611-001"
    assert ml.calculated_f_value == pytest.approx(8.5)
    assert ml.mean_hold_temperature == pytest.approx(121.45)


@pytest.mark.unit
def test_process_labels_skips_missing_quality(
    sample_features: SensorFeatures,
    sample_quality_map: dict[str, QualityResult],
) -> None:
    features_map = {
        "BATCH-20260611-001": sample_features,
        "BATCH-NO-QUALITY": SensorFeatures(
            batch_id="BATCH-NO-QUALITY",
            max_temperature=120.0,
            min_temperature=25.0,
            mean_hold_temperature=120.0,
            std_hold_temperature=0.1,
            mean_hold_pressure=200.0,
            pressure_stability=0.2,
            actual_hold_duration=15.0,
            come_up_duration=4.0,
            cooling_duration=10.0,
            temp_overshoot=-1.0,
        ),
    }
    ml_features = process_labels(features_map, sample_quality_map)
    assert len(ml_features) == 1
    assert ml_features[0].batch_id == "BATCH-20260611-001"
