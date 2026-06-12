from __future__ import annotations

from datetime import datetime

import pytest

from src.schemas.batch import Batch, ProcessRecipe
from src.schemas.enums import ProcessPhase
from src.schemas.sensor import SensorReading


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "unit: 단위 테스트 (외부 의존성 없음)")
    config.addinivalue_line("markers", "integration: 통합 테스트 (파일/DB 접근 포함)")
    config.addinivalue_line("markers", "slow: 실행 시간이 긴 테스트 (ML 학습 등)")
    config.addinivalue_line("markers", "e2e: E2E 통합 테스트 (전체 파이프라인 실행)")


@pytest.fixture
def valid_batch() -> Batch:
    """유효한 배치 인스턴스 — 정상 케이스 기본값."""
    return Batch(
        batch_id="BATCH-20260611-001",
        product_code="PROD-001",
        product_name="레토르트 카레",
        retort_id="RETORT-01",
        operator_id="OP-001",
        started_at=datetime(2026, 6, 11, 8, 0, 0),
        ended_at=datetime(2026, 6, 11, 9, 2, 0),
        recipe_id="RECIPE-001",
        total_units=500,
    )


@pytest.fixture
def valid_recipe() -> ProcessRecipe:
    """유효한 공정 레시피 인스턴스."""
    return ProcessRecipe(
        recipe_id="RECIPE-001",
        product_code="PROD-001",
        target_temperature=121.0,
        target_pressure=200.0,
        hold_duration_min=30.0,
        target_f_value=8.0,
        created_at=datetime(2026, 1, 1),
    )


@pytest.fixture
def valid_sensor_reading() -> SensorReading:
    """유효한 센서 측정값 인스턴스."""
    return SensorReading(
        reading_id="READ-20260611-001",
        batch_id="BATCH-20260611-001",
        timestamp=datetime(2026, 6, 11, 8, 30, 0),
        phase=ProcessPhase.HOLD,
        temperature=121.5,
        pressure=205.0,
        elapsed_minutes=30.0,
    )


@pytest.fixture
def sample_batch_id() -> str:
    """표준 배치 ID 문자열."""
    return "BATCH-20260611-001"
