from __future__ import annotations

from datetime import UTC, datetime

import pytest

from src.exceptions import FeatureEngineeringError
from src.pipelines.feature_engineering import (
    SensorFeatures,
    _duration_minutes,
    _phase_readings,
    aggregate_features,
    engineer_features_for_batch,
)
from src.schemas.enums import ProcessPhase
from src.schemas.sensor import SensorReading


def _reading(
    phase: ProcessPhase,
    temperature: float,
    pressure: float,
    elapsed: float,
    idx: int = 0,
) -> SensorReading:
    return SensorReading(
        reading_id=f"READ-{idx:06d}",
        batch_id="BATCH-20260611-001",
        timestamp=datetime(2026, 6, 11, 8, idx, tzinfo=UTC),
        phase=phase,
        temperature=temperature,
        pressure=pressure,
        elapsed_minutes=elapsed,
    )


@pytest.fixture
def sample_readings() -> list[SensorReading]:
    come_up = [
        _reading(ProcessPhase.COME_UP, 25.0 + i * 16, 101.0 + i * 16, float(i), i) for i in range(5)
    ]
    hold = [
        _reading(ProcessPhase.HOLD, 121.0 + i * 0.1, 202.0 + i * 0.1, 20.0 + i * 2, 5 + i)
        for i in range(10)
    ]
    cooling = [
        _reading(ProcessPhase.COOLING, 121.0 - i * 16, 200.0 - i * 20, 45.0 + i * 3, 15 + i)
        for i in range(5)
    ]
    return come_up + hold + cooling


@pytest.mark.unit
def test_phase_readings_filters_correctly(sample_readings: list[SensorReading]) -> None:
    hold = _phase_readings(sample_readings, ProcessPhase.HOLD)
    assert len(hold) == 10
    assert all(r.phase == ProcessPhase.HOLD for r in hold)


@pytest.mark.unit
def test_duration_minutes_single_reading() -> None:
    readings = [_reading(ProcessPhase.HOLD, 121.0, 202.0, 20.0)]
    assert _duration_minutes(readings) == 0.0


@pytest.mark.unit
def test_aggregate_features_no_hold_raises(sample_readings: list[SensorReading]) -> None:
    come_up_only = [r for r in sample_readings if r.phase == ProcessPhase.COME_UP]
    with pytest.raises(FeatureEngineeringError):
        aggregate_features(come_up_only, target_temperature=121.0)


@pytest.mark.unit
def test_aggregate_features_values(sample_readings: list[SensorReading]) -> None:
    features: SensorFeatures = aggregate_features(sample_readings, target_temperature=121.0)
    assert features["batch_id"] == "BATCH-20260611-001"
    assert features["max_temperature"] >= 121.0
    assert features["min_temperature"] <= 25.0
    assert features["mean_hold_temperature"] == pytest.approx(121.45, abs=0.1)
    assert features["std_hold_temperature"] >= 0.0
    assert features["actual_hold_duration"] == pytest.approx(18.0)
    assert features["come_up_duration"] == pytest.approx(4.0)


@pytest.mark.unit
def test_engineer_features_for_batch_returns_sensor_features(
    sample_readings: list[SensorReading],
) -> None:
    features = engineer_features_for_batch(
        "BATCH-20260611-001", sample_readings, target_temperature=121.0
    )
    assert isinstance(features, dict)
    assert "mean_hold_temperature" in features
