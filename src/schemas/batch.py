from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, model_validator


class ProcessRecipe(BaseModel):
    recipe_id: str
    product_code: str
    target_temperature: float = Field(
        gt=100.0,
        lt=140.0,
        description="목표 유지 온도 (°C), 정상 범위: 100~140°C",
    )
    target_pressure: float = Field(gt=0.0, description="목표 유지 압력 (kPa)")
    hold_duration_min: float = Field(gt=0.0, description="목표 유지 시간 (분)")
    target_f_value: float = Field(ge=6.0, description="목표 F₀값 (분), 최소 기준: 6.0")
    version: str = "1.0"
    created_at: datetime


class Batch(BaseModel):
    batch_id: str = Field(
        pattern=r"^BATCH-\d{8}-\d{3}$",
        description="예: BATCH-20260610-001",
    )
    product_code: str
    product_name: str
    retort_id: str
    operator_id: str
    started_at: datetime
    ended_at: datetime
    recipe_id: str
    total_units: int = Field(gt=0)
    is_anomalous: bool = False
    notes: str = ""

    @model_validator(mode="after")
    def end_after_start(self) -> Batch:
        if self.ended_at <= self.started_at:
            raise ValueError("ended_at must be after started_at")
        return self

    @property
    def duration_minutes(self) -> float:
        return (self.ended_at - self.started_at).total_seconds() / 60
