from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, model_validator

from src.validators.rules import F_VALUE_THRESHOLD, SCORE_MAX, SCORE_MIN


class QualityResult(BaseModel):
    result_id: str
    batch_id: str
    f_value: float = Field(ge=0.0, description="계산된 F₀값 (분)")
    f_value_pass: bool
    appearance_score: int = Field(ge=SCORE_MIN, le=SCORE_MAX)
    texture_score: int = Field(ge=SCORE_MIN, le=SCORE_MAX)
    color_score: int = Field(ge=SCORE_MIN, le=SCORE_MAX)
    overall_pass: bool
    inspected_at: datetime
    inspector_id: str

    @model_validator(mode="after")
    def validate_f_pass_consistency(self) -> QualityResult:
        expected = self.f_value >= F_VALUE_THRESHOLD
        if self.f_value_pass != expected:
            raise ValueError(
                f"f_value_pass={self.f_value_pass} inconsistent with "
                f"f_value={self.f_value} (threshold={F_VALUE_THRESHOLD})"
            )
        return self
