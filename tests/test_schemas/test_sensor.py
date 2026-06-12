from datetime import UTC, datetime

from pydantic import ValidationError
import pytest

from src.schemas.enums import ProcessPhase
from src.schemas.sensor import SensorReading

TS = datetime(2026, 6, 10, 8, 10, 0, tzinfo=UTC)

VALID = {
    "reading_id": "READ-001",
    "batch_id": "BATCH-20260610-001",
    "timestamp": TS,
    "phase": ProcessPhase.HOLD,
    "temperature": 121.1,
    "pressure": 205.0,
    "elapsed_minutes": 15.0,
}


def test_valid_reading():
    r = SensorReading(**VALID)
    assert r.phase == ProcessPhase.HOLD


def test_temperature_too_high():
    with pytest.raises(ValidationError):
        SensorReading(**{**VALID, "temperature": 155.0})


def test_temperature_negative():
    with pytest.raises(ValidationError):
        SensorReading(**{**VALID, "temperature": -1.0})


def test_invalid_phase():
    with pytest.raises(ValidationError):
        SensorReading(**{**VALID, "phase": "unknown_phase"})
