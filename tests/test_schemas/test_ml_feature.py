from pydantic import ValidationError
import pytest

from src.schemas.ml_feature import MLFeature

VALID = {
    "batch_id": "BATCH-20260610-001",
    "max_temperature": 122.5,
    "min_temperature": 20.0,
    "mean_hold_temperature": 121.2,
    "std_hold_temperature": 0.3,
    "mean_hold_pressure": 206.0,
    "pressure_stability": 1.2,
    "actual_hold_duration": 20.0,
    "come_up_duration": 18.5,
    "cooling_duration": 25.0,
    "temp_overshoot": 1.4,
    "calculated_f_value": 8.7,
}


def test_valid_feature():
    f = MLFeature(**VALID)
    assert f.calculated_f_value == 8.7


def test_max_less_than_min_temperature():
    with pytest.raises(ValidationError):
        MLFeature(**{**VALID, "max_temperature": 10.0, "min_temperature": 20.0})


def test_negative_std():
    with pytest.raises(ValidationError):
        MLFeature(**{**VALID, "std_hold_temperature": -0.1})


def test_zero_hold_duration():
    with pytest.raises(ValidationError):
        MLFeature(**{**VALID, "actual_hold_duration": 0.0})
