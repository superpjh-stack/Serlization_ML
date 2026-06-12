from datetime import UTC, datetime

from pydantic import ValidationError
import pytest

from src.schemas.quality import QualityResult

TS = datetime(2026, 6, 10, 10, 0, 0, tzinfo=UTC)

VALID = {
    "result_id": "RES-001",
    "batch_id": "BATCH-20260610-001",
    "f_value": 8.5,
    "f_value_pass": True,
    "appearance_score": 4,
    "texture_score": 4,
    "color_score": 5,
    "overall_pass": True,
    "inspected_at": TS,
    "inspector_id": "INS-001",
}


def test_valid_result():
    r = QualityResult(**VALID)
    assert r.f_value_pass is True


def test_f_pass_inconsistent_with_value():
    # f_value=8.5 이면 f_value_pass=True 여야 함
    with pytest.raises(ValidationError):
        QualityResult(**{**VALID, "f_value_pass": False})


def test_f_value_below_threshold_pass_false():
    # f_value < 6.0 이면 f_value_pass=False 여야 함
    r = QualityResult(**{**VALID, "f_value": 5.0, "f_value_pass": False})
    assert r.f_value_pass is False


def test_score_out_of_range():
    with pytest.raises(ValidationError):
        QualityResult(**{**VALID, "appearance_score": 6})
