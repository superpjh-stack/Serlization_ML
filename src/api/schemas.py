from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    batch_id: str = ""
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


class PredictResponse(BaseModel):
    batch_id: str
    predicted_f_value: float
    pass_fail: bool
    confidence: str  # "HIGH" | "LOW"


class BatchPredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[PredictRequest]


class BatchPredictResponse(BaseModel):
    results: list[PredictResponse]
    total: int
    n_pass: int
    n_fail: int


class HealthResponse(BaseModel):
    status: str  # "ok" | "degraded"
    model_loaded: bool
    model_path: str
