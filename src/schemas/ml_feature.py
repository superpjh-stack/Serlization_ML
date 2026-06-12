from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class MLFeature(BaseModel):
    batch_id: str

    # 온도 특성
    max_temperature: float
    min_temperature: float
    mean_hold_temperature: float
    std_hold_temperature: float = Field(ge=0.0)

    # 압력 특성
    mean_hold_pressure: float
    pressure_stability: float = Field(ge=0.0, description="압력 표준편차 — 낮을수록 안정적")

    # 시간 특성
    actual_hold_duration: float = Field(gt=0.0)
    come_up_duration: float = Field(gt=0.0)
    cooling_duration: float = Field(gt=0.0)

    # 편차 특성
    temp_overshoot: float = Field(description="목표 온도 초과량 (°C), 음수 = 미달")

    # ML 레이블
    calculated_f_value: float = Field(ge=0.0, description="ML 예측 타깃: F₀값 (분)")

    @model_validator(mode="after")
    def max_gte_min(self) -> MLFeature:
        if self.max_temperature < self.min_temperature:
            raise ValueError("max_temperature must be >= min_temperature")
        return self
