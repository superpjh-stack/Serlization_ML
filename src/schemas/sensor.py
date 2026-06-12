from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from src.validators.rules import TEMPERATURE_MAX, TEMPERATURE_MIN

from .enums import ProcessPhase


class SensorReading(BaseModel):
    reading_id: str
    batch_id: str
    timestamp: datetime
    phase: ProcessPhase
    temperature: float = Field(
        ge=TEMPERATURE_MIN, le=TEMPERATURE_MAX, description="레토르트 내부 온도 (°C)"
    )
    pressure: float = Field(ge=0.0, description="레토르트 내부 압력 (kPa)")
    elapsed_minutes: float = Field(ge=0.0, description="공정 시작 후 경과 시간 (분)")

    @field_validator("temperature")
    @classmethod
    def temperature_in_range(cls, v: float) -> float:
        if not (TEMPERATURE_MIN <= v <= TEMPERATURE_MAX):
            raise ValueError(f"온도 범위 초과: {v}°C (허용: {TEMPERATURE_MIN}~{TEMPERATURE_MAX}°C)")
        return v
