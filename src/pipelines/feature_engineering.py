from __future__ import annotations

import statistics
from typing import TypedDict

from src.exceptions import FeatureEngineeringError
from src.logging_config import bind_batch_context, clear_batch_context, get_logger
from src.schemas.enums import ProcessPhase
from src.schemas.sensor import SensorReading

logger = get_logger(__name__)


class SensorFeatures(TypedDict):
    batch_id: str
    max_temperature: float
    min_temperature: float
    mean_hold_temperature: float
    std_hold_temperature: float
    mean_hold_pressure: float
    pressure_stability: float
    actual_hold_duration: float
    come_up_duration: float
    cooling_duration: float
    temp_overshoot: float


def _phase_readings(
    readings: list[SensorReading],
    phase: ProcessPhase,
) -> list[SensorReading]:
    """특정 phase의 측정값 필터링."""
    return [r for r in readings if r.phase == phase]


def _duration_minutes(readings: list[SensorReading]) -> float:
    """측정값 리스트의 총 소요 시간 (분). elapsed_minutes max - min."""
    if len(readings) < 2:
        return 0.0
    return max(r.elapsed_minutes for r in readings) - min(r.elapsed_minutes for r in readings)


def aggregate_features(
    readings: list[SensorReading],
    target_temperature: float,
) -> SensorFeatures:
    """SensorReading 리스트 → SensorFeatures dict 집계."""
    hold = _phase_readings(readings, ProcessPhase.HOLD)
    if not hold:
        raise FeatureEngineeringError(
            feature_name="hold_phase",
            message="No hold-phase readings found",
        )
    come_up = _phase_readings(readings, ProcessPhase.COME_UP)
    cooling = _phase_readings(readings, ProcessPhase.COOLING)

    hold_temps = [r.temperature for r in hold]
    hold_pressures = [r.pressure for r in hold]
    mean_hold_temp = statistics.mean(hold_temps)

    return SensorFeatures(
        batch_id=readings[0].batch_id,
        max_temperature=max(r.temperature for r in readings),
        min_temperature=min(r.temperature for r in readings),
        mean_hold_temperature=mean_hold_temp,
        std_hold_temperature=statistics.stdev(hold_temps) if len(hold_temps) > 1 else 0.0,
        mean_hold_pressure=statistics.mean(hold_pressures),
        pressure_stability=statistics.stdev(hold_pressures) if len(hold_pressures) > 1 else 0.0,
        actual_hold_duration=_duration_minutes(hold),
        come_up_duration=_duration_minutes(come_up),
        cooling_duration=_duration_minutes(cooling),
        temp_overshoot=mean_hold_temp - target_temperature,
    )


def engineer_features_for_batch(
    batch_id: str,
    readings: list[SensorReading],
    target_temperature: float,
) -> SensorFeatures:
    """배치별 피처 집계 진입점. structlog batch_id 컨텍스트 사용."""
    bind_batch_context(batch_id)
    try:
        logger.info("feature_engineering_started", reading_count=len(readings))
        features = aggregate_features(readings, target_temperature)
        logger.info("feature_engineering_complete")
        return features
    finally:
        clear_batch_context()
