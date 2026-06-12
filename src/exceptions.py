from __future__ import annotations

from typing import Any


class SterilizationMLError(Exception):
    """모든 도메인 예외의 기반 클래스."""

    def __init__(
        self,
        message: str,
        code: str = "STERILIZATION_ML_ERROR",
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.context: dict[str, Any] = context or {}

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(code={self.code!r}, message={self.message!r})"


# ── Data Validation ───────────────────────────────────────────────────────────


class DataValidationError(SterilizationMLError):
    """입력 데이터 검증 실패."""

    def __init__(
        self,
        message: str,
        code: str = "DATA_VALIDATION_ERROR",
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code, context)


class BatchValidationError(DataValidationError):
    """Batch 모델 검증 실패."""

    def __init__(
        self,
        batch_id: str,
        message: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message,
            code="BATCH_VALIDATION_ERROR",
            context={"batch_id": batch_id, **(context or {})},
        )
        self.batch_id = batch_id


class SensorDataError(DataValidationError):
    """센서 측정값 범위 위반."""

    def __init__(
        self,
        sensor_id: str,
        value: float,
        message: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message,
            code="SENSOR_DATA_ERROR",
            context={"sensor_id": sensor_id, "value": value, **(context or {})},
        )
        self.sensor_id = sensor_id
        self.value = value


# ── Pipeline ──────────────────────────────────────────────────────────────────


class PipelineError(SterilizationMLError):
    """파이프라인 실행 오류."""

    def __init__(
        self,
        message: str,
        code: str = "PIPELINE_ERROR",
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code, context)


class IngestionError(PipelineError):
    """데이터 수집/적재 실패."""

    def __init__(
        self,
        source: str,
        message: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message,
            code="INGESTION_ERROR",
            context={"source": source, **(context or {})},
        )
        self.source = source


class FeatureEngineeringError(PipelineError):
    """피처 변환 실패."""

    def __init__(
        self,
        feature_name: str,
        message: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message,
            code="FEATURE_ENGINEERING_ERROR",
            context={"feature_name": feature_name, **(context or {})},
        )
        self.feature_name = feature_name


# ── Model ─────────────────────────────────────────────────────────────────────


class ModelError(SterilizationMLError):
    """ML 모델 관련 오류."""

    def __init__(
        self,
        message: str,
        code: str = "MODEL_ERROR",
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code, context)


class ModelNotFoundError(ModelError):
    """모델 파일 없음."""

    def __init__(
        self,
        model_path: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            f"Model not found: {model_path}",
            code="MODEL_NOT_FOUND",
            context={"model_path": model_path, **(context or {})},
        )
        self.model_path = model_path


class PredictionError(ModelError):
    """추론 실패."""

    def __init__(
        self,
        model_id: str,
        message: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message,
            code="PREDICTION_ERROR",
            context={"model_id": model_id, **(context or {})},
        )
        self.model_id = model_id


# ── Quality Check ─────────────────────────────────────────────────────────────


class QualityCheckError(SterilizationMLError):
    """품질 기준 미달."""

    def __init__(
        self,
        batch_id: str,
        f_value: float,
        threshold: float,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            f"F-value {f_value:.2f} below threshold {threshold:.2f} for batch {batch_id}",
            code="QUALITY_CHECK_FAILED",
            context={
                "batch_id": batch_id,
                "f_value": f_value,
                "threshold": threshold,
                **(context or {}),
            },
        )
        self.batch_id = batch_id
        self.f_value = f_value
        self.threshold = threshold
