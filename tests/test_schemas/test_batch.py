from datetime import UTC, datetime

from pydantic import ValidationError
import pytest

from src.schemas.batch import Batch, ProcessRecipe

T0 = datetime(2026, 6, 10, 8, 0, 0, tzinfo=UTC)
T1 = datetime(2026, 6, 10, 9, 0, 0, tzinfo=UTC)

VALID_RECIPE = {
    "recipe_id": "RCP-001",
    "product_code": "PROD-A",
    "target_temperature": 121.1,
    "target_pressure": 205.0,
    "hold_duration_min": 20.0,
    "target_f_value": 8.0,
    "created_at": T0,
}

VALID_BATCH = {
    "batch_id": "BATCH-20260610-001",
    "product_code": "PROD-A",
    "product_name": "레토르트 카레",
    "retort_id": "RT-01",
    "operator_id": "OP-001",
    "started_at": T0,
    "ended_at": T1,
    "recipe_id": "RCP-001",
    "total_units": 500,
}


def test_valid_recipe():
    r = ProcessRecipe(**VALID_RECIPE)
    assert r.target_f_value == 8.0


def test_recipe_f_value_below_minimum():
    with pytest.raises(ValidationError):
        ProcessRecipe(**{**VALID_RECIPE, "target_f_value": 5.9})


def test_recipe_temperature_out_of_range():
    with pytest.raises(ValidationError):
        ProcessRecipe(**{**VALID_RECIPE, "target_temperature": 150.0})


def test_valid_batch():
    b = Batch(**VALID_BATCH)
    assert b.batch_id == "BATCH-20260610-001"
    assert b.duration_minutes == 60.0


def test_batch_id_invalid_format():
    with pytest.raises(ValidationError):
        Batch(**{**VALID_BATCH, "batch_id": "INVALID-001"})


def test_batch_end_before_start():
    with pytest.raises(ValidationError):
        Batch(**{**VALID_BATCH, "ended_at": T0, "started_at": T1})
