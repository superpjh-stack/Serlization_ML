from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request

from src.api.schemas import (
    BatchPredictRequest,
    BatchPredictResponse,
    HealthResponse,
    PredictRequest,
    PredictResponse,
)
from src.exceptions import ModelNotFoundError
from src.logging_config import get_logger
from src.models.predictor import load_model, predict_f_value, predict_pass_fail
from src.validators.rules import F_VALUE_THRESHOLD

logger = get_logger(__name__)


def _confidence(predicted: float, threshold: float) -> str:
    return "HIGH" if abs(predicted - threshold) > 2.0 else "LOW"


def _predict_one(pipeline: object, req: PredictRequest, threshold: float) -> PredictResponse:
    features = req.model_dump(exclude={"batch_id"})
    predicted = predict_f_value(pipeline, features)
    pass_fail = predict_pass_fail(pipeline, features, threshold=threshold)
    return PredictResponse(
        batch_id=req.batch_id,
        predicted_f_value=round(predicted, 4),
        pass_fail=pass_fail,
        confidence=_confidence(predicted, threshold),
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    model_path = Path(os.environ.get("MODEL_PATH", "models/best_model.joblib"))
    try:
        app.state.model = load_model(model_path)
        app.state.model_path = str(model_path)
        logger.info("model_loaded", path=str(model_path))
    except ModelNotFoundError:
        app.state.model = None
        app.state.model_path = str(model_path)
        logger.warning("model_not_found", path=str(model_path))
    yield
    app.state.model = None


app = FastAPI(title="멸균 F₀ 추론 API", version="1.0.0", lifespan=lifespan)


@app.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    """모델 로드 상태 반환."""
    loaded = request.app.state.model is not None
    return HealthResponse(
        status="ok" if loaded else "degraded",
        model_loaded=loaded,
        model_path=request.app.state.model_path,
    )


@app.post("/predict", response_model=PredictResponse)
def predict(body: PredictRequest, request: Request) -> PredictResponse:
    """단일 배치 F₀ 예측."""
    pipeline = request.app.state.model
    if pipeline is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    threshold = float(os.environ.get("F0_THRESHOLD", F_VALUE_THRESHOLD))
    result = _predict_one(pipeline, body, threshold)
    logger.info(
        "predict_complete",
        batch_id=body.batch_id,
        predicted_f_value=result.predicted_f_value,
        pass_fail=result.pass_fail,
    )
    return result


@app.post("/predict/batch", response_model=BatchPredictResponse)
def predict_batch(body: BatchPredictRequest, request: Request) -> BatchPredictResponse:
    """복수 배치 F₀ 예측."""
    pipeline = request.app.state.model
    if pipeline is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    threshold = float(os.environ.get("F0_THRESHOLD", F_VALUE_THRESHOLD))
    results = [_predict_one(pipeline, item, threshold) for item in body.items]
    n_pass = sum(1 for r in results if r.pass_fail)
    logger.info(
        "batch_predict_complete",
        total=len(results),
        n_pass=n_pass,
        n_fail=len(results) - n_pass,
    )
    return BatchPredictResponse(
        results=results,
        total=len(results),
        n_pass=n_pass,
        n_fail=len(results) - n_pass,
    )
